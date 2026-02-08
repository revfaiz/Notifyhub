from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.models.notification import Notification, NotificationChannel
from app.models.user import User
from app.models.preference import UserPreference
from app.api.schemas import NotificationCreate, NotificationBroadcast
from app.core.redis import get_redis_client
from app.services.email import send_notification_email
import json


class NotificationService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_notification(self, notification_data: NotificationCreate) -> Notification:
        """Create and send a notification."""
        # Get user preferences
        result = await self.db.execute(
            select(UserPreference).where(UserPreference.user_id == notification_data.user_id)
        )
        preferences = result.scalar_one_or_none()
        
        # Check if notification type is enabled
        if preferences and notification_data.type.value not in preferences.enabled_types:
            return None
        
        # Create notification
        notification = Notification(
            user_id=notification_data.user_id,
            type=notification_data.type,
            channel=notification_data.channel,
            title=notification_data.title,
            message=notification_data.message
        )
        
        self.db.add(notification)
        await self.db.commit()
        await self.db.refresh(notification)
        
        # Send via appropriate channels
        await self._send_notification(notification, preferences)
        
        return notification
    
    async def _send_notification(self, notification: Notification, preferences: UserPreference):
        """Send notification through appropriate channels."""
        # In-app notification (via WebSocket)
        if preferences and preferences.in_app_enabled and notification.channel in [NotificationChannel.IN_APP, NotificationChannel.BOTH]:
            await self._send_websocket_notification(notification)
        
        # Email notification
        if preferences and preferences.email_enabled and notification.channel in [NotificationChannel.EMAIL, NotificationChannel.BOTH]:
            await self._send_email_notification(notification)
    
    async def _send_websocket_notification(self, notification: Notification):
        """Publish notification to Redis for WebSocket delivery."""
        redis = await get_redis_client()
        
        message = {
            "type": "notification",
            "data": {
                "id": notification.id,
                "title": notification.title,
                "message": notification.message,
                "type": notification.type.value,
                "created_at": notification.created_at.isoformat()
            }
        }
        
        # Publish to user-specific channel
        await redis.publish(f"user:{notification.user_id}", json.dumps(message))
    
    async def _send_email_notification(self, notification: Notification):
        """Queue email notification via Celery."""
        # Get user email
        result = await self.db.execute(select(User).where(User.id == notification.user_id))
        user = result.scalar_one_or_none()
        
        if user:
            # Queue email task
            send_notification_email.delay(
                recipient_email=user.email,
                subject=notification.title,
                body=notification.message
            )
    
    async def broadcast_to_users(self, broadcast_data: NotificationBroadcast, user_ids: List[int]) -> int:
        """Send notification to specific users."""
        count = 0
        for user_id in user_ids:
            notification_data = NotificationCreate(
                user_id=user_id,
                title=broadcast_data.title,
                message=broadcast_data.message,
                type=broadcast_data.type,
                channel=broadcast_data.channel
            )
            await self.create_notification(notification_data)
            count += 1
        
        return count
    
    async def broadcast_to_all(self, broadcast_data: NotificationBroadcast) -> int:
        """Send notification to all active users."""
        result = await self.db.execute(select(User).where(User.is_active == True))
        users = result.scalars().all()
        
        user_ids = [user.id for user in users]
        return await self.broadcast_to_users(broadcast_data, user_ids)
