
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
