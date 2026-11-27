import json
import os
from pathlib import Path

QUEUE_FILE = Path(__file__).resolve().parent.parent / "data" / "pending_messages.json"


def save_queue(messages: dict[str, list[dict]]) -> None:
    QUEUE_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary_file = QUEUE_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(messages, file, ensure_ascii=False)
        file.flush()
        os.fsync(file.fileno())

    temporary_file.replace(QUEUE_FILE)


def load_queue() -> dict[str, list[dict]]:
    if not QUEUE_FILE.exists():
        return {}

    with QUEUE_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)
