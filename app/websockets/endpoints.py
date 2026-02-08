from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from app.websockets.manager import manager
from app.core.security import decode_access_token
from app.core.database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User
import json

router = APIRouter()


async def get_user_from_token(token: str, db: AsyncSession) -> User:
    """Validate WebSocket token and get user."""
    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        
        if user_id is None:
            return None
        
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        
        return user if user and user.is_active else None
    except Exception:
        return None


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
):
    """WebSocket endpoint for real-time notifications."""
    # Validate token and get user
    async for db in get_db():
        user = await get_user_from_token(token, db)
        break
    
    if not user:
        await websocket.close(code=1008, reason="Invalid or expired token")
        return
    
    user_id = user.id
    
    # Connect
    await manager.connect(websocket, user_id)
    
    try:
        # Send connection confirmation
        await manager.send_personal_message(
            json.dumps({"type": "connected", "data": {"user_id": user_id}}),
            websocket
        )
        
        # Listen for messages from client
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Handle ping/pong for keep-alive
            if message.get("type") == "ping":
                await manager.send_personal_message(
                    json.dumps({"type": "pong"}),
                    websocket
                )
    
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
        print(f"User {user_id} disconnected")
    
    except Exception as e:
        print(f"WebSocket error for user {user_id}: {e}")
        manager.disconnect(websocket, user_id)
