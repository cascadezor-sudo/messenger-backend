from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from storage.message_queue import get_messages
from ws.connections import add_connection, remove_connection
from ws.messages import handle_message

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await websocket.accept()
    add_connection(user_id, websocket)
    try:
        for queued_message in get_messages(user_id):
            await websocket.send_json(queued_message)

        while True:
            message = await websocket.receive_text()
            response = await handle_message(message, user_id)
            await websocket.send_text(response)
    except WebSocketDisconnect:
        print(f"Client disconnected: {user_id}")

    finally:
        remove_connection(user_id, websocket)
