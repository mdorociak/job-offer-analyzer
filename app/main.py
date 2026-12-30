from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, Response

from app.db import connect, migrate
from app.extraction.routes import router

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    with connect() as conn:
        migrate(conn)
    yield

app = FastAPI(title="Job Offer Analyzer", lifespan=lifespan)
app.include_router(router)

@app.get("/health")
def health(response: Response) -> dict[str, str | None]:
    try:    
        with connect() as conn:
            row = conn.execute(
                "SELECT extversion FROM pg_extension WHERE extname = 'vector';"
            ).fetchone()
    except psycopg.OperationalError:
        response.status_code = 503
        return {"database": "unavailable", "vector": None}

    if row is None:
        response.status_code = 503
        return {"database": "ok", "vector": None}
    
    return {"database": "ok", "vector": row[0]}