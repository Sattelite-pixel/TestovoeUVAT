from collections.abc import AsyncIterator
from typing import Annotated

import asyncpg
import redis.asyncio as aioredis
from fastapi import Depends

from app.database import get_pool
from app.redis_client import get_redis


async def get_db_pool() -> asyncpg.Pool:
    return get_pool()


async def get_redis_client() -> aioredis.Redis:
    return get_redis()


DbPool = Annotated[asyncpg.Pool, Depends(get_db_pool)]
RedisClient = Annotated[aioredis.Redis, Depends(get_redis_client)]
