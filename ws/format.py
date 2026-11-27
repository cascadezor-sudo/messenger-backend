import json


def parse_message(message: str) -> dict:
    try:
        data = json.loads(message)

    except json.JSONDecodeError:
        return {"error": "Invalid JSON format"}

    if not isinstance(data, dict):
        return {"error": "Message must be a JSON object"}

    return data
