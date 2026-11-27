from fastapi import FastAPI

from http_api.errors import register_exception_handlers as register_http_error_handlers
from http_api.routes import router as http_router
from ws.endpoint import router as ws_router

app = FastAPI()
register_http_error_handlers(app)
app.include_router(http_router)
app.include_router(ws_router)
