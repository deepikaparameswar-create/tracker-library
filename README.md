# Tracker Library

A full-stack Tracker application built as part of the ATRIBS Full Stack Bootcamp.

## Technologies

### Backend
- Python 3.13
- FastAPI
- SQLAlchemy
- PostgreSQL
- Alembic
- Pytest
- Ruff
- Mypy

### Frontend
- React
- TypeScript
- Vite
- Nginx

### DevOps
- Docker
- Docker Compose
- GitHub Actions

## Run It

### Prerequisites
- Docker Desktop
- Docker Compose

### Setup

1. Clone the repository.
2. Create the local environment file:

```powershell
Copy-Item .env.example .env
```

3. Start the application:

```powershell
docker compose up -d --build
```

4. Check container status:

```powershell
docker compose ps
```

### Application URLs

- Frontend: http://localhost:8080
- Backend API: http://localhost:8000
- API health: http://localhost:8000/health
- API documentation: http://localhost:8000/docs

### Stop the application

```powershell
docker compose down
```

PostgreSQL data is stored in a named Docker volume and remains available after stopping containers.

To remove containers and database volume:

```powershell
docker compose down -v
```

WARNING: The `-v` option deletes persisted database data.

## Decisions

- Used multi-stage Docker build for the frontend.
- Used a lightweight Python base image for the API.
- Configured non-root users in API and frontend containers.
- Added container health checks.
- Used Docker Compose health-based service dependencies.
- Stored PostgreSQL data in a named volume.
- Kept environment-specific configuration outside Docker images.
- Added GitHub Actions CI for automated checks and Docker image builds.

## Known Gaps

- The frontend currently uses a mock record service and is not yet fully integrated with the backend API.
- Production deployment configuration, HTTPS, and production secrets management are not included.

## CI

GitHub Actions workflow: `.github/workflows/ci.yml`

The workflow runs on pushes and pull requests to the main branch.

It performs:
- Python dependency installation
- Ruff lint checks
- Mypy strict type checks
- Database migrations
- Backend tests
- Frontend dependency installation
- Frontend lint and tests
- Frontend production build
- Backend and frontend Docker image builds

## Database Persistence

PostgreSQL uses a named Docker volume (`postgres_data`) to preserve data across container restarts and normal `docker compose down` operations.
