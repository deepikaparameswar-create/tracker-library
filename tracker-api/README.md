
# Tracker REST API

A REST API built using Python and FastAPI for managing team asset and request records.

## Features

- Create new records
- View all records
- View a single record by ID
- Update existing records
- Filter and sort records
- Search records by title or description
- Paginate record listings
- Manage record status transitions
- Input validation using Pydantic
- Consistent JSON error responses
- Automatic API documentation using OpenAPI

## Technologies Used

- Python 3.13
- FastAPI
- Pydantic
- Uvicorn
- Pytest
- Ruff
- Mypy

## Project Structure

```text
tracker-api/
|-- app/
|   |-- __init__.py
|   |-- main.py
|   |-- models.py
|   |-- schemas.py
|   |-- services.py
|   |-- errors.py
|-- tests/
|   |-- test_main.py
|-- requirements.txt
|-- README.md
|-- run.py
|-- .gitignore
```

## Installation

Navigate to the API folder:

```bash
cd tracker-api
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the Application

```bash
python run.py
```

The default API address is:

`http://127.0.0.1:8000`

The default port is 8000. You can configure another port using the PORT environment variable.

## API Documentation

Interactive Swagger documentation:

`http://127.0.0.1:8000/docs`

OpenAPI JSON:

`http://127.0.0.1:8000/openapi.json`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Health check |
| POST | /records | Create a record |
| GET | /records | List records |
| GET | /records/{record_id} | Get a record |
| PATCH | /records/{record_id} | Update a record |
| POST | /records/{record_id}/transition | Change record status |

## Record Categories

- hardware
- software
- access
- other

## Record Statuses

- new
- in_review
- approved
- fulfilled
- rejected

## Run Tests

```bash
python -m pytest -v
```

## Code Quality Checks

Run Ruff:

```bash
ruff check .
```

Run Mypy:

```bash
mypy --strict app
```

## Data Storage

This practice version stores records in memory. Data is reset when the application restarts.

## License

This project is created for educational and bootcamp practice purposes.

## HTTP API Testing

The HTTP API test suite uses a real HTTP client to test the running FastAPI server.

Start the server in one terminal:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Run HTTP tests in another terminal:

```powershell
python -m pytest tests/test_api_http.py -v
```

The test suite covers:
- Health endpoint
- Record creation, reading, listing, and updating
- Valid and invalid status transitions
- Missing records
- Invalid JSON and error responses
- Title length boundaries (2, 3, 120, 121)
- Pagination limit boundaries (0, 1, 100, 101)
- Empty PATCH requests
- Unknown paths and unsupported methods

## Debugging Log

### Bug 1: Illegal Status Transition

- **Symptom:** An invalid status transition could return a successful response instead of HTTP 409.
- **Hypothesis:** The transition validation condition was not being enforced.
- **Test:** Temporarily disabled the illegal-transition condition and ran the HTTP test.
- **Cause:** The validation condition was bypassed.
- **Fix:** Restored the condition that checks whether the target status is allowed.
- **Guarding test:** `test_http_illegal_transition` verifies that invalid transitions return HTTP 409.

### Bug 2: Internal Exception Details Leak

- **Symptom:** An unexpected server error exposed the internal exception message in the API response.
- **Hypothesis:** The unexpected exception handler was returning the original exception message.
- **Test:** Temporarily changed the error response to use `str(exc)`. The test detected `SECRET_INTERNAL_ERROR_TEST` in the response.
- **Cause:** Internal exception details were included in the client-facing error message.
- **Fix:** Restored the generic message: "An unexpected server error occurred."
- **Guarding test:** Verified that the HTTP response did not expose internal exception details before removing the temporary debug route and test.

## Decisions

- Records are stored in memory for this practice assignment; no database connection is used by the API.
- HTTP tests use a separate HTTP client to verify API behaviour from the client's perspective.
- Error responses use consistent JSON structures and generic messages for unexpected server errors.
- Record status transitions are validated against the allowed transition rules.

## Known Gaps

- PostgreSQL integration is not implemented in the API.
- Records are stored in memory and are not persistent.
- SQL schema and query exercises are maintained separately from the running API.

## SQL and Database Schema

PostgreSQL 16 is used for the Day 6 database exercises.

### Database Setup

Create the database:

```sql
CREATE DATABASE tracker_db;

### Schema Decisions

- Used BIGINT identity primary keys to generate increasing IDs without reusing generated IDs.
- Added named CHECK constraints for title, description, owner, category and status.
- Used TIMESTAMPTZ for created_at, updated_at and changed_at.
- Added indexes for status/category/date filtering, title search and status history lookup.
- Added a foreign key from status_events to records with ON DELETE CASCADE.
- Running schema.sql a second time stops with an error because the tables already exist. Existing data is not modified.

### Known Database Gaps

- The FastAPI application still uses in-memory storage.
- PostgreSQL is used separately for Day 6 SQL and schema practice.
- The API is not connected to PostgreSQL yet.
