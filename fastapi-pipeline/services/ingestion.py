import json
from datetime import date, datetime

import requests
from fastapi import HTTPException
from sqlalchemy.orm import Session

from config import FLASK_BASE_URL
from models.customer import Customer


def normalize_customer_record(customer: dict) -> dict:
    normalized = dict(customer)

    dob = normalized.get("date_of_birth")
    if isinstance(dob, str) and dob:
        normalized["date_of_birth"] = date.fromisoformat(dob)

    created = normalized.get("created_at")
    if isinstance(created, str) and created:
        normalized["created_at"] = datetime.fromisoformat(created.replace("Z", "+00:00"))

    address = normalized.get("address")
    if isinstance(address, dict):
        normalized["address"] = json.dumps(address)

    return normalized


def fetch_all_customers() -> list[dict]:
    page = 1
    limit = 10
    all_customers: list[dict] = []

    while True:
        try:
            response = requests.get(
                f"{FLASK_BASE_URL}/api/customers",
                params={"page": page, "limit": limit},
                timeout=60,
            )
            response.raise_for_status()
            data = response.json()
            customers_batch = data.get("data", [])

            if not customers_batch:
                break

            all_customers.extend(customers_batch)

            total = data.get("total", len(all_customers))
            if len(all_customers) >= total:
                break

            page += 1
        except requests.RequestException as e:
            raise HTTPException(
                status_code=502,
                detail=f"Failed to fetch source data from Flask service: {e}",
            )
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Unexpected ingestion error while reading source data: {e}",
            )

    return all_customers


def upsert_customers(db: Session, customers: list[dict]) -> int:
    for payload in customers:
        customer_id = payload["customer_id"]
        existing = db.query(Customer).filter(Customer.customer_id == customer_id).first()

        if existing:
            existing.first_name = payload.get("first_name")
            existing.last_name = payload.get("last_name")
            existing.email = payload.get("email")
            existing.phone = payload.get("phone")
            existing.address = payload.get("address")
            existing.date_of_birth = payload.get("date_of_birth")
            existing.account_balance = payload.get("account_balance")
            existing.created_at = payload.get("created_at")
        else:
            db.add(Customer(**payload))

    db.commit()
    return len(customers)


def run_ingestion(db: Session) -> int:
    raw = fetch_all_customers()
    normalized = [normalize_customer_record(c) for c in raw]
    return upsert_customers(db, normalized)
