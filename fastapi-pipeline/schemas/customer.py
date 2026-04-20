from pydantic import BaseModel


class IngestResponse(BaseModel):
    status: str = "success"
    records_processed: int
