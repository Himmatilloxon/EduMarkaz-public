import logging
from typing import Dict
from uuid import UUID
from fastapi import WebSocket

from fastapi.encoders import jsonable_encoder

logger = logging.getLogger(__name__)

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[UUID, WebSocket] = {}
        self.online_users: set[UUID] = set()

    async def connect(self, user_id: UUID, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        self.online_users.add(user_id)

    def disconnect(self, user_id: UUID):
        self.active_connections.pop(user_id, None)
        self.online_users.discard(user_id)

    async def send_personal_message(self, user_id: UUID, message: dict):
        ws = self.active_connections.get(user_id)
        if ws:
            try:
                logger.debug(f"[WS SEND] Sending to {user_id}: {message}")
                await ws.send_json(jsonable_encoder(message))
            except Exception as e:
                logger.error(f"[WS ERROR] Failed to send message to {user_id}: {e}")

    async def broadcast(self, user_ids: list[UUID], message: dict):
        for uid in user_ids:
            await self.send_personal_message(uid, message)

    async def set_online(self, user_id: UUID):
        self.online_users.add(user_id)

    def is_online(self, user_id: UUID) -> bool:
        return user_id in self.online_users


manager = ConnectionManager()