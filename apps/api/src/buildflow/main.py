import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException

from buildflow.core.exception_handlers import (
    app_exception_handler,
    http_exception_handler,
    unexpected_exception_handler,
    validation_exception_handler,
)
from buildflow.core.exceptions import AppException
from buildflow.core.logging_config import setup_logging
from buildflow.infrastructure.database.engine import engine
from buildflow.middleware.request_logging import RequestLoggingMiddleware
from buildflow.modules.auth.router import router as auth_router
from buildflow.modules.health.router import router as health_router
from buildflow.modules.users.router import router as users_router

setup_logging()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logger.info("Starting BuildFlow API")

    try:
        yield
    finally:
        logger.info("Shutting down BuildFlow API")
        engine.dispose()
        logger.info("Database connections disposed")


app = FastAPI(
    title="BuildFlow API",
    description="Backend API for the BuildFlow application",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(
    StarletteHTTPException,
    http_exception_handler,
)
app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)
app.add_exception_handler(Exception, unexpected_exception_handler)

app.add_middleware(RequestLoggingMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID"],
)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(users_router)
