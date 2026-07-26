import logging

from fastapi import APIRouter, HTTPException, Request
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/healthz")
async def healthz(request: Request) -> dict[str, str]:
    checks = {"db": "up", "redis": "up"}

    try:
        async with request.app.state.engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except SQLAlchemyError:
        logger.exception("Health check: database ping failed")
        checks["db"] = "down"

    try:
        await request.app.state.redis.ping()
    except RedisError:
        logger.exception("Health check: redis ping failed")
        checks["redis"] = "down"

    if all(status == "up" for status in checks.values()):
        return {"status": "ok", **checks}

    raise HTTPException(status_code=503, detail={"status": "unavailable", **checks})
