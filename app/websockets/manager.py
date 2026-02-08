from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, Set
import json
import asyncio
from app.core.redis import get_redis_client


class ConnectionManager:
    def __init__(self):
        # Store active connections: {user_id: set of WebSocket connections}
        self.active_connections: Dict[int, Set[WebSocket]] = {}
        self.redis_tasks: Dict[int, asyncio.Task] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        
        self.active_connections[user_id].add(websocket)
        
        # Start Redis listener for this user if not already running
        if user_id not in self.redis_tasks:
            task = asyncio.create_task(self._listen_redis_channel(user_id))
            self.redis_tasks[user_id] = task
        
        print(f"User {user_id} connected. Total connections: {len(self.active_connections[user_id])}")
    
    def disconnect(self, websocket: WebSocket, user_id: int):
        """Remove a WebSocket connection."""
        if user_id in self.active_connections:
            self.active_connections[user_id].discard(websocket)
            
            # If no more connections for this user, cancel Redis listener
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
                
                if user_id in self.redis_tasks:
                    self.redis_tasks[user_id].cancel()
                    del self.redis_tasks[user_id]
        
        print(f"User {user_id} disconnected")
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Send a message to a specific WebSocket connection."""
        await websocket.send_text(message)
    
    async def send_to_user(self, user_id: int, message: dict):
        """Send a message to all connections of a specific user."""
        if user_id in self.active_connections:
            disconnected = set()
            
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    print(f"Error sending to connection: {e}")
                    disconnected.add(connection)
            
            # Clean up disconnected connections
            for connection in disconnected:
                self.disconnect(connection, user_id)
    
    async def broadcast(self, message: dict):
        """Broadcast a message to all connected users."""
        for user_id in list(self.active_connections.keys()):
            await self.send_to_user(user_id, message)
    
    async def _listen_redis_channel(self, user_id: int):
        """Listen to Redis pub/sub channel for user notifications."""
        redis = await get_redis_client()
        pubsub = redis.pubsub()
        
        channel = f"user:{user_id}"
        await pubsub.subscribe(channel)
        
        try:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    data = json.loads(message["data"])
                    await self.send_to_user(user_id, data)
        except asyncio.CancelledError:
            await pubsub.unsubscribe(channel)
            await pubsub.close()
        except Exception as e:
            print(f"Error in Redis listener for user {user_id}: {e}")


# Global connection manager instance
manager = ConnectionManager()
