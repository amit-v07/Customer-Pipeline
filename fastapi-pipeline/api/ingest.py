from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from api.deps import get_db
from schemas.customer import IngestResponse
from services.ingestion import run_ingestion

router = APIRouter()


@router.post("/ingest", response_model=IngestResponse)
def ingest_data(db: Session = Depends(get_db)) -> IngestResponse:
    try:
        count = run_ingestion(db)
        return IngestResponse(status="success", records_processed=count)
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")
