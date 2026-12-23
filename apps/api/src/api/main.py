from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.core.logging_config import setup_logging
from api.middleware.request_logging import RequestLoggingMiddleware
from api.modules.auth.router import router as auth_router
from api.modules.health.router import router as health_router
from api.modules.users.router import router as users_router

setup_logging()

app = FastAPI(
    title="BuildFlow API",
    description="Backend API for the BuildFlow application",
    version="0.1.0",
)

app.add_middleware(RequestLoggingMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(users_router)
