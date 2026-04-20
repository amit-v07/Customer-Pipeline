# Customer Data Pipeline

This project builds a data pipeline with three Docker services:
- **Flask Mock Server**: Serves mock customer data.
- **FastAPI Ingestion Pipeline**: Fetches paginated data from Flask, upserts into PostgreSQL (SQLAlchemy), and exposes read APIs.
- **PostgreSQL Database**: The database.

## Project layout

```
customer-pipeline/
├── docker-compose.yml
├── README.md
├── flask-server/
│   ├── app.py                 # Flask app factory
│   ├── routes/                # Blueprints (health, customers)
│   ├── services/              # JSON data loading
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── fastapi-pipeline/
    ├── main.py                # FastAPI app + router wiring
    ├── config.py              # Environment settings
    ├── database.py            # Engine, session, init_db
    ├── models/customer.py     # SQLAlchemy model
    ├── schemas/customer.py    # Pydantic response models
    ├── services/ingestion.py # Fetch from Flask, normalize, upsert
    ├── api/                   # Route modules (health, ingest, customers)
    ├── Dockerfile
    └── requirements.txt
```

## Configuration / environment

The assessment spec defines environment in **`docker-compose.yml`** (not a committed `.env` file):

| Variable | Where set | Purpose |
|----------|-----------|---------|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | `postgres` service | Database bootstrap |
| `DATABASE_URL` | `pipeline-service` | SQLAlchemy + Postgres connection (matches spec: `postgresql://postgres:password@postgres:5432/customer_db`) |
| `FLASK_BASE_URL` | `pipeline-service` | Ingestion calls the mock API inside the compose network (`http://mock-server:5000`) |

There is **no checked-in `.env`** (secrets stay out of Git; `.gitignore` lists `.env`).

For **local** FastAPI runs (outside Docker), copy `fastapi-pipeline/.env.example` to `fastapi-pipeline/.env` and adjust hosts (`localhost` instead of `postgres` / `mock-server`). `config.py` loads that file via `python-dotenv` if present.

## Setup & Run

Ensure you have Docker and Docker Compose installed.

1. Navigate to the project root (`customer-pipeline/`)
2. Run the following command to build and start the services:
   ```bash
   docker compose up -d --build
   ```
3. To view logs:
   ```bash
   docker compose logs -f
   ```

## Endpoints

### 1. Flask Mock Server (Port 5000)
- `GET http://localhost:5000/api/health`
- `GET http://localhost:5000/api/customers?page=1&limit=10`
- `GET http://localhost:5000/api/customers/<id>`

### 2. FastAPI Pipeline (Port 8000)
- `GET http://localhost:8000/api/health`
- `POST http://localhost:8000/api/ingest` (Trigger pipeline to load data from Flask)
- `GET http://localhost:8000/api/customers?page=1&limit=10` (Read loaded data from PG via SQLAlchemy)
- `GET http://localhost:8000/api/customers/<id>`

## Quick Test Commands

```bash
docker compose up -d --build --remove-orphans
curl "http://localhost:5000/api/health"
curl "http://localhost:5000/api/customers?page=1&limit=5"
curl -X POST "http://localhost:8000/api/ingest"
curl "http://localhost:8000/api/customers?page=1&limit=5"
curl "http://localhost:8000/api/customers/446fca1f-52e4-4125-99f7-45299ecd54b4"
```

## End-to-End Verification

The following E2E flow has been validated:

1. Start stack with:
   ```bash
   docker compose up -d --build --remove-orphans
   ```
2. Verify Flask health:
   - `GET /api/health` -> `{"status":"healthy","service":"flask-mock-server"}`
3. Verify Flask pagination:
   - `GET /api/customers?page=1&limit=5` -> returns 5 records with `total: 25`
4. Trigger FastAPI ingestion:
   - `POST /api/ingest` -> `{"status":"success","records_processed":25}`
5. Verify FastAPI paginated read:
   - `GET /api/customers?page=1&limit=5` -> returns 5 records with `total: 25`
6. Verify FastAPI single-customer read:
   - `GET /api/customers/{id}` -> returns customer payload for valid id
7. Optional: missing id returns HTTP 404 on `GET /api/customers/{id}`


## Submission Checklist

- [x] All 3 services start with `docker compose up -d --build`
- [x] Flask serves customer data with pagination
- [x] FastAPI ingests data from Flask into PostgreSQL successfully
- [x] FastAPI paginated and single-customer API endpoints work
- [x] Docker setup and README test flow documented

**Confirmed (E2E, 2026-04-21):** `docker compose ps` shows `postgres` (healthy), `mock-server` (up, port 5000), `pipeline-service` (up, port 8000). Flask health OK; Flask `GET /api/customers?page=1&limit=5` returns `total: 25`; `POST /api/ingest` returns `{"status":"success","records_processed":25}`; FastAPI `GET /api/customers?page=1&limit=5` returns `total: 25`; single-customer GET returns 200 for a known id and 404 for a missing id.
