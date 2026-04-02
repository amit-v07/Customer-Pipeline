# Customer Data Pipeline

This project builds a data pipeline with three Docker services:
- **Flask Mock Server**: Serves mock customer data.
- **FastAPI Ingestion Pipeline**: Pulls data from the Flask server using `dlt`, saves it into PostgreSQL, and provides a query endpoint using SQLAlchemy.
- **PostgreSQL Database**: The database.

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
