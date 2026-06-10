from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.exceptions import SppError, spp_error_handler
from app.config import settings
from app.database import close_db, init_db
from app.redis_client import close_redis, init_redis
from app.routes import api, sse


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await init_redis()
    yield
    await close_redis()
    await close_db()


app = FastAPI(
    title="SPP Management API",
    description="Микросервис управления справочником СПП",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api.router, prefix="/api")
app.include_router(sse.router, prefix="/api")

app.add_exception_handler(SppError, spp_error_handler)


@app.get("/health")
async def health():
    return {"status": "ok"}
