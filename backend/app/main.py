from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from pydantic import BaseModel, Field
import redis
import os
import json
from datetime import datetime, timezone

# Redis client (for cache)
redis_url = os.getenv("REDIS_URL", "redis://redis:6379/0")
redis_client = redis.from_url(redis_url)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    redis_client.close()


app = FastAPI(
    title="DevOps шаблон API",
    description="Backend API (FastAPI) для шаблона сервиса: PostgreSQL + Redis + React",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "Привет из FastAPI backend", "status": "ok"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.get("/db/status")
async def db_status():
    """Проверка подключения к PostgreSQL."""
    from app.database import engine
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"database": "connected"}
    except Exception as e:
        return {"database": "error", "message": str(e)}


@app.get("/cache/test")
async def cache_test():
    """Проверка Redis-кэша — увеличивает счётчик."""
    try:
        count = redis_client.incr("visit_count")
        redis_client.expire("visit_count", 3600)
        return {"cached_count": count, "redis": "connected"}
    except Exception as e:
        return {"error": str(e), "redis": "error"}


class DemoWriteBody(BaseModel):
    service: str = Field(default="manual", min_length=1, max_length=50)
    message: str = Field(default="hello", min_length=1, max_length=500)


@app.post("/demo/write")
async def demo_write(body: DemoWriteBody):
    """
    Демонстрационная запись в PostgreSQL и Redis.
    - PostgreSQL: вставляет строку в `health_log(service)`
    - Redis: сохраняет JSON в ключ `demo:last_write` (TTL 1 час)
    """
    from app.database import engine

    payload = {
        "service": body.service,
        "message": body.message,
        "written_at": datetime.now(timezone.utc).isoformat(),
    }

    result: dict = {"postgres": "unknown", "redis": "unknown"}

    # Write to PostgreSQL
    try:
        with engine.begin() as conn:
            conn.execute(
                text("INSERT INTO health_log (service) VALUES (:service)"),
                {"service": body.service},
            )
        result["postgres"] = "written"
    except Exception as e:
        result["postgres"] = "error"
        result["postgres_error"] = str(e)

    # Write to Redis
    try:
        redis_client.setex("demo:last_write", 3600, json.dumps(payload))
        result["redis"] = "written"
    except Exception as e:
        result["redis"] = "error"
        result["redis_error"] = str(e)

    return {"result": result, "payload": payload}


@app.get("/demo/read")
async def demo_read():
    """
    Демонстрационное чтение из PostgreSQL и Redis.
    - PostgreSQL: читает последнюю строку из `health_log`
    - Redis: читает `demo:last_write`
    """
    from app.database import engine

    out: dict = {"postgres": None, "redis": None}

    # Read from PostgreSQL
    try:
        with engine.connect() as conn:
            row = conn.execute(
                text(
                    "SELECT id, checked_at, service "
                    "FROM health_log "
                    "ORDER BY checked_at DESC, id DESC "
                    "LIMIT 1"
                )
            ).mappings().first()
        out["postgres"] = dict(row) if row else None
    except Exception as e:
        out["postgres"] = {"error": str(e)}

    # Read from Redis
    try:
        raw = redis_client.get("demo:last_write")
        out["redis"] = json.loads(raw) if raw else None
    except Exception as e:
        out["redis"] = {"error": str(e)}

    return out
