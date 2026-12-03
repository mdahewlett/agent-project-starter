from fastapi import APIRouter

from app.models.health import HealthResponse

router = APIRouter()


@router.get("/health", operation_id="getHealth", tags=["health"])
async def get_health() -> HealthResponse:
    return HealthResponse(status="ok")
