from fastapi import WebSocket

connections: dict[str, WebSocket] = {}


def add_connection(user_id: str, websocket: WebSocket) -> None:
    connections[user_id] = websocket


def get_connection(user_id: str) -> WebSocket | None:
    return connections.get(user_id)


def remove_connection(user_id: str, websocket: WebSocket) -> None:
    if connections.get(user_id) is websocket:
        del connections[user_id]
