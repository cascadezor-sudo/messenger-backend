from fastapi import WebSocketDisconnect

from storage.message_queue import add_message
from ws.connections import get_connection, remove_connection


async def handle_send(data: dict, user_id: str) -> str:
    recipient_id = data.get("recipient_id")
    message_id = data.get("id")
    payload = data.get("payload")

    if not isinstance(recipient_id, str) or not recipient_id:
        return "recipient_id must be a non-empty string"
    if not isinstance(message_id, str) or not message_id:
        return "id must be a non-empty string"
    if not isinstance(payload, str):
        return "payload must be a string"

    recipient_socket = get_connection(recipient_id)

    if recipient_socket is None:
        add_message(recipient_id, data)
        return "Message queued"

    try:
        await recipient_socket.send_json(data)
        return "Message sent to connection"
    except (WebSocketDisconnect, RuntimeError, OSError):
        remove_connection(recipient_id, recipient_socket)
        add_message(recipient_id, data)
        return "Message queued"
