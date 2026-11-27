from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter()


@router.get("/health")
async def health_check():
    return {"status": "healthy"}


@router.get("/ready")
async def ready_check():
    return {"status": "ready"}


@router.get("/ws-test")
async def websocket_test_page():
    return FileResponse(Path(__file__).resolve().parent.parent / "static" / "ws_test.html")
