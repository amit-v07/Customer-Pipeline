from fastapi import APIRouter
from sqlalchemy import text

from database import engine

router = APIRouter()


@router.get("/health")
def health() -> dict:
    db_status = "error"
    if engine is not None:
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            db_status = "connected"
        except Exception:
            pass

    return {"status": "healthy", "service": "fastapi-pipeline", "db": db_status}
