import json
from typing import Any

import redis.asyncio as aioredis

from app.config import settings

redis_client: aioredis.Redis | None = None

REDIS_PREFIX = "calc:"


async def init_redis() -> None:
    global redis_client
    redis_client = aioredis.from_url(settings.redis_url, decode_responses=True)


async def close_redis() -> None:
    global redis_client
    if redis_client:
        await redis_client.close()
        redis_client = None


def get_redis() -> aioredis.Redis:
    if redis_client is None:
        raise RuntimeError("Redis client is not initialized")
    return redis_client


async def save_calculation(calc_id: str, data: dict[str, Any]) -> None:
    client = get_redis()
    await client.setex(
        f"{REDIS_PREFIX}{calc_id}",
        settings.redis_ttl_seconds,
        json.dumps(data, ensure_ascii=False, default=str),
    )


async def get_calculation(calc_id: str) -> dict[str, Any] | None:
    client = get_redis()
    raw = await client.get(f"{REDIS_PREFIX}{calc_id}")
    if raw is None:
        return None
    return json.loads(raw)


async def delete_calculation(calc_id: str) -> None:
    client = get_redis()
    await client.delete(f"{REDIS_PREFIX}{calc_id}")
