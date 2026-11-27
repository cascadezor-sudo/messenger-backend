from storage.message_queue import delete_message


async def handle_ack(data: dict, user_id: str) -> str:
    message_id = data.get("id")

    if not isinstance(message_id, str) or not message_id:
        return "id must be a non-empty string"

    deleted = delete_message(user_id, message_id)

    if deleted:
        return "Message removed from queue"

    return "Message not in queue"
