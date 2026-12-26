import logging

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from buildflow.infrastructure.database.engine import engine

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Health"])


@router.get("/")
def root():
    return {
        "message": "Welcome to BuildFlow API",
        "status": "running",
    }


@router.get("/health")
def health_check():
    """Liveness check: confirms that the API process is running."""
    return {
        "status": "healthy",
        "service": "buildflow-api",
    }


@router.get("/health/ready")
def readiness_check():
    """Readiness check: confirms that PostgreSQL is reachable."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "ready",
            "service": "buildflow-api",
            "database": "connected",
        }

    except SQLAlchemyError:
        logger.warning("Database readiness check failed")

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is currently unavailable",
        ) from None
