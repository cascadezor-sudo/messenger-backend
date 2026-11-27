from ws.format import parse_message
from ws.handlers.ack import handle_ack
from ws.handlers.echo import handle_echo
from ws.handlers.ping import handle_ping
from ws.handlers.send import handle_send

handlers = {
    "echo": handle_echo,
    "ping": handle_ping,
    "ack": handle_ack,
    "send": handle_send,
}


async def handle_message(message: str, user_id: str) -> str:
    data = parse_message(message)

    if "error" in data:
        return data["error"]

    message_type = data.get("type")
    if not isinstance(message_type, str):
        return "Unknown message type"

    handler = handlers.get(message_type)

    if handler is None:
        return "Unknown message type"
    return await handler(data, user_id)
