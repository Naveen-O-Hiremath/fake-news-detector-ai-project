"""Liveness/readiness probes used by Docker/Kubernetes health checks."""

from fastapi import APIRouter

from app.api.schemas import HealthResponse
from app.infrastructure.cache.redis_client import check_redis_connection
from app.infrastructure.database.session import check_db_connection

router = APIRouter(prefix="/health", tags=["health"])


@router.get("/live", response_model=HealthResponse)
async def liveness() -> HealthResponse:
    """Process is up. Does not check dependencies — used for restart decisions."""
    return HealthResponse(status="ok")


@router.get("/ready", response_model=HealthResponse)
async def readiness() -> HealthResponse:
    """Process + dependencies are reachable — used to gate traffic routing."""
    db_ok, redis_ok = await check_db_connection(), await check_redis_connection()
    deps = {"database": "ok" if db_ok else "down", "redis": "ok" if redis_ok else "down"}
    overall = "ok" if all(v == "ok" for v in deps.values()) else "degraded"
    return HealthResponse(status=overall, dependencies=deps)
