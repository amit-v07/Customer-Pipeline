from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from api.deps import get_db
from models.customer import Customer

router = APIRouter()


def _customer_to_dict(c: Customer) -> dict:
    return {
        "customer_id": c.customer_id,
        "first_name": c.first_name,
        "last_name": c.last_name,
        "email": c.email,
        "phone": c.phone,
        "address": c.address,
        "date_of_birth": c.date_of_birth.isoformat() if c.date_of_birth else None,
        "account_balance": float(c.account_balance) if c.account_balance else None,
        "created_at": c.created_at.isoformat() if c.created_at else None,
    }


@router.get("/customers")
def list_customers(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
) -> dict:
    try:
        total = db.query(Customer).count()
        offset = (page - 1) * limit
        rows = db.query(Customer).offset(offset).limit(limit).all()
        return {
            "data": [_customer_to_dict(c) for c in rows],
            "page": page,
            "limit": limit,
            "total": total,
        }
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"Database querying error: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get("/customers/{customer_id}")
def get_customer_by_id(customer_id: str, db: Session = Depends(get_db)) -> dict:
    try:
        customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
        if customer is None:
            raise HTTPException(status_code=404, detail="Customer not found")
        return _customer_to_dict(customer)
    except HTTPException:
        raise
    except SQLAlchemyError as e:
        raise HTTPException(status_code=500, detail=f"Database querying error: {str(e)}")
