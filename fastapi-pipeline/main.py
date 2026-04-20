from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.customers import router as customers_router
from api.health import router as health_router
from api.ingest import router as ingest_router
from database import init_db


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Customer pipeline", lifespan=lifespan)

app.include_router(health_router, prefix="/api")
app.include_router(ingest_router, prefix="/api")
app.include_router(customers_router, prefix="/api")
