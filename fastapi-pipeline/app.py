import os
import requests
import time
from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import create_engine, Column, Integer, String, DECIMAL, Date, text
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.dialects.postgresql import JSONB, TIMESTAMP
from sqlalchemy.exc import SQLAlchemyError
import dlt

app = FastAPI()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@postgres:5432/customer_db")
FLASK_BASE_URL = os.getenv("FLASK_BASE_URL", "http://flask-server:5000")

# SQLAlchemy Setup
try:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
except Exception as e:
    engine = None
    SessionLocal = None
    print(f"Failed to create database engine: {e}")

Base = declarative_base()

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(String(36), unique=True, nullable=False, index=True)
    first_name = Column(String(100))
    last_name = Column(String(100))
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(20))
    address = Column(JSONB)
    date_of_birth = Column(Date)
    account_balance = Column(DECIMAL(15, 2))
    created_at = Column(TIMESTAMP(timezone=True))
    ingested_at = Column(TIMESTAMP(timezone=True), server_default=text("now()"))

# Create tables on startup
@app.on_event("startup")
def startup_event():
    if engine is not None:
        try:
            Base.metadata.create_all(bind=engine)
        except Exception as e:
            print(f"Error creating tables: {e}")

# Database Dependency
def get_db():
    if SessionLocal is None:
        raise HTTPException(status_code=500, detail="Database not configured")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# dlt resource generator
@dlt.resource(name="customers", write_disposition="merge", primary_key="customer_id")
def fetch_customers():
    page = 1
    total_pages = 1
    limit = 10
    
    while page <= total_pages:
        try:
            response = requests.get(f"{FLASK_BASE_URL}/api/customers", params={"page": page, "limit": limit})
            response.raise_for_status()
            data = response.json()
            
            # update total pages from response
            total_pages = data.get("total_pages", page)
            customers_batch = data.get("data", [])
            
            if not customers_batch:
                break
                
            yield customers_batch
            page += 1
        except requests.RequestException as e:
            print(f"Error fetching page {page}: {e}")
            break
        except Exception as e:
            print(f"Unknown error fetching page {page}: {e}")
            break

@app.get("/api/health")
def health():
    db_status = "error"
    if engine is not None:
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            db_status = "connected"
        except Exception:
            pass
        
    return {"status": "healthy", "service": "fastapi-pipeline", "db": db_status}

@app.post("/api/ingest")
def ingest_data():
    start_time = time.time()
    try:
        pipeline = dlt.pipeline(
            pipeline_name="customer_pipeline",
            destination=dlt.destinations.postgres(credentials=DATABASE_URL),
            dataset_name="public"
        )
        
        info = pipeline.run(fetch_customers())
        duration = time.time() - start_time
        
        if info.has_failed_jobs:
            return {"status": "error", "message": "Some jobs failed during ingestion", "details": str(info)}
            
        return {
            "status": "success",
            "records_ingested_info": str(info),
            "duration_seconds": round(duration, 2)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")

@app.get("/api/customers")
def get_customers(page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100)):
    if SessionLocal is None:
        raise HTTPException(status_code=500, detail="Database not configured")
        
    db = SessionLocal()
    try:
        total = db.query(Customer).count()
        offset = (page - 1) * limit
        customers = db.query(Customer).offset(offset).limit(limit).all()
        
        result_data = []
        for c in customers:
            result_data.append({
                "id": c.id,
                "customer_id": c.customer_id,
                "first_name": c.first_name,
                "last_name": c.last_name,
                "email": c.email,
                "phone": c.phone,
                "address": c.address,
                "date_of_birth": c.date_of_birth.isoformat() if c.date_of_birth else None,
                "account_balance": float(c.account_balance) if c.account_balance else None,
                "created_at": c.created_at.isoformat() if c.created_at else None,
                "ingested_at": c.ingested_at.isoformat() if c.ingested_at else None
            })
            
        return {
            "data": result_data,
            "page": page,
            "limit": limit,
            "total": total
        }
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"Database querying error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
    finally:
        db.close()
