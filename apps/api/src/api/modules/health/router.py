from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/")
async def root():
    return {
        "message": "Welcome to BuildFlow API",
        "status": "running",
    }


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "buildflow-api",
    }
