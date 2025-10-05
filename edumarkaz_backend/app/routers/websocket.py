import logging

from fastapi import WebSocket, WebSocketDisconnect, Depends, APIRouter
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from edumarkaz_backend.app.cruds.users import get_user_by_id
from shared.database import get_db
from edumarkaz_backend.app.models.chat_models.message import Message
from shared.websocket.status_manager import RedisOnlineStatusManager
from shared.websocket.ws_manager import manager
from edumarkaz_backend.app.cruds import chat as crud_chat
from edumarkaz_backend.app.schemas.chat_schemas.message import MessageOut

logger = logging.getLogger("websocket.chat")

ws_router = APIRouter(tags=["WebSocket"])


@ws_router.websocket("/ws/chat/{user_id}")
async def chat_socket(websocket: WebSocket, user_id: UUID, db: AsyncSession = Depends(get_db)):
    logger.info(f"🔌 New WebSocket connection for user {user_id}")

    user = await get_user_by_id(db, user_id)
    if not user:
        logger.warning(f"❌ User {user_id} not found, closing socket.")
        await websocket.close()
        return

    await manager.connect(user_id, websocket)
    await RedisOnlineStatusManager.mark_online(user_id)
    logger.info(f"✅ WebSocket accepted and marked user {user_id} as online")

    # Notify other users
    for recipient_id in manager.active_connections:
        if recipient_id != user_id:
            logger.info(f"📢 Broadcasting online status of {user_id} to {recipient_id}")
            await manager.send_personal_message(recipient_id, {
                "type": "status_push",
                "data": {
                    "user_id": str(user_id),
                    "status": "online"
                }
            })

    try:
        while True:
            data = await websocket.receive_json()
            logger.info(f"📩 Received WebSocket data from {user_id}: {data}")

            msg_type = data.get("type")
            payload = data.get("data")

            if msg_type == "chat_message":
                logger.info(f"💬 User {user_id} sent message to chat {payload['chat_id']}")

                chat_id = UUID(payload["chat_id"])
                recipient_id = UUID(payload["recipient_id"])
                text = payload["text"]

                message = await crud_chat.create_message(db, chat_id=chat_id, sender_id=user_id, recipient_id=recipient_id, text=text)

                message_data = {
                    "type": "chat_message",
                    "data": MessageOut.model_validate(message).model_dump()
                }

                await manager.send_personal_message(recipient_id, message_data)
                logger.info(f"[WS:CHAT_MESSAGE-SENT] Chat message sent to {recipient_id}")
                await manager.send_personal_message(user_id, message_data)
                logger.info(f"[WS:CHAT_MESSAGE-SENT] Message sent to sender {user_id}")

                # Push updated chat previews
                from edumarkaz_backend.app.cruds.chat import build_chat_preview_for_user

                recipient_preview = await build_chat_preview_for_user(db, chat_id, recipient_id)
                logger.debug(f"📋 Built chat preview for recipient {recipient_id}")

                sender_preview = await build_chat_preview_for_user(db, chat_id, user_id)
                logger.debug(f"📋 Built chat preview for sender {user_id}")

                await manager.send_personal_message(recipient_id, {
                    "type": "chat_preview",
                    "data": recipient_preview.model_dump()
                })
                logger.info(f"🔄 Sent chat preview to recipient {recipient_id}")

                await manager.send_personal_message(user_id, {
                    "type": "chat_preview",
                    "data": sender_preview.model_dump()
                })
                logger.info(f"🔄 Sent chat preview to sender {user_id}")

            elif msg_type == "typing":
                logger.debug(f"✍️ Typing indicator from {user_id} to {payload['recipient_id']}")
                recipient_id = UUID(payload["recipient_id"])
                await manager.send_personal_message(recipient_id, {
                    "type": "typing",
                    "data": {"chat_id": payload["chat_id"], "user_id": str(user_id)}
                })


            elif msg_type == "seen":

                message_id = payload.get("message_id")
                if not message_id:
                    logger.warning(f"[WS:SEEN] Missing message_id from user {user_id}")
                    return
                try:
                    mid = UUID(message_id)
                except ValueError:
                    logger.warning(f"[WS:SEEN] Invalid UUID format: {message_id}")
                    return

                await crud_chat.mark_message_as_seen(db, mid, user_id)
                logger.info(f"[WS:SEEN] User {user_id} marked message {mid} as seen")
                # Notify the sender if needed
                result = await db.execute(select(Message).filter_by(id=mid))
                message = result.scalar_one_or_none()
                if message and message.sender_id != user_id:
                    await manager.send_personal_message(message.sender_id, {
                        "type": "seen",
                        "data": {
                            "message_id": str(mid),
                            "seen_by": str(user_id)
                        }
                    })
                    logger.info(f"[WS:SEEN-SEND] Message {mid} send as seen to {message.sender_id}")


            elif msg_type == "status_ping":

                await RedisOnlineStatusManager.mark_online(user_id)
                logger.debug(f"🔄 Refreshed online TTL for {user_id}")

                # inside your websocket loop
                from edumarkaz_backend.app.cruds.chat import get_chat_partners  # create this if you don't have

                # Only get users who are in a chat with current user
                chat_partners = await get_chat_partners(db, user_id)

                for recipient_id in chat_partners:
                    if recipient_id in manager.active_connections and recipient_id != user_id:
                        await manager.send_personal_message(recipient_id, {
                            "type": "status_push",
                            "data": {
                                "user_id": str(user_id),
                                "status": "online"
                            }
                        })
                        logger.info(f"Status push sent to recipient {recipient_id}")

            elif msg_type == "offline":
                logger.info(f"📴 User {user_id} sent offline signal")
                await RedisOnlineStatusManager.mark_offline(user_id)

                # Notify active chat partners
                from edumarkaz_backend.app.cruds.chat import get_chat_partners
                chat_partners = await get_chat_partners(db, user_id)

                for recipient_id in chat_partners:
                    if recipient_id in manager.active_connections and recipient_id != user_id:
                        await manager.send_personal_message(recipient_id, {
                            "type": "status_push",
                            "data": {
                                "user_id": str(user_id),
                                "status": "offline"
                            }
                        })

                await websocket.close()
                logger.info(f"🔌 Closed WebSocket after offline signal from {user_id}")

            else:
                logger.warning(f"⚠️ Unknown message type from {user_id}: {msg_type}")

    except WebSocketDisconnect:
        logger.info(f"❌ WebSocket disconnected for user {user_id}")
        manager.disconnect(user_id)
        await RedisOnlineStatusManager.mark_offline(user_id)

        # Broadcast offline status
        for recipient_id in manager.active_connections:
            if recipient_id != user_id:
                logger.info(f"📢 Notifying {recipient_id} that {user_id} is offline")
                await manager.send_personal_message(recipient_id, {
                    "type": "status_push",
                    "data": {
                        "user_id": str(user_id),
                        "status": "offline"
                    }
                })