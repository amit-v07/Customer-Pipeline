from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from config import DATABASE_URL

try:
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
except Exception as e:
    engine = None
    SessionLocal = None
    print(f"Failed to create database engine: {e}")

Base = declarative_base()


def init_db() -> None:
    if engine is None:
        return
    from models.customer import Customer  # noqa: F401

    try:
        with engine.begin() as conn:
            conn.execute(text("DROP TABLE IF EXISTS customers"))
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"Error creating tables: {e}")
