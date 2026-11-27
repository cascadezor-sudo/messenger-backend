from storage.queue_file import load_queue, save_queue

pending_messages: dict[str, list[dict]] = load_queue()


def add_message(recipient_id: str, message: dict) -> None:
    if recipient_id not in pending_messages:
        pending_messages[recipient_id] = []

    pending_messages[recipient_id].append(message)
    save_queue(pending_messages)


def get_messages(recipient_id: str) -> list[dict]:
    return pending_messages.get(recipient_id, []).copy()


def delete_message(recipient_id: str, message_id: str) -> bool:
    messages = pending_messages.get(recipient_id, [])
    for message in messages:
        if message.get("id") == message_id:
            messages.remove(message)
            save_queue(pending_messages)
            return True
    return False
