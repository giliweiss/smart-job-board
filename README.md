# Interview Prep API - Hello World with Database

A simple FastAPI application with PostgreSQL database connection for interview preparation.

## Features

- `/` - Hello World endpoint
- `/health` - Database connectivity check with write verification

## Tech Stack

- FastAPI
- PostgreSQL 15 (Docker)
- SQLAlchemy ORM
- Pydantic
- uvicorn

## Setup Instructions

### 1. Start PostgreSQL Database

```bash
docker run --name interview-postgres -e POSTGRES_PASSWORD=password -e POSTGRES_DB=testdb -p 5432:5432 -d postgres:15
```

### 2. Create Virtual Environment

```bash
uv venv
.venv\Scripts\activate  # Windows
# or
source .venv/bin/activate  # Linux/Mac
```

### 3. Install Dependencies

```bash
uv sync
```

Or if using pip directly:
```bash
uv pip install -e .
```

### 4. Run the Application

```bash
uv run uvicorn src.main:app --reload
```

The API will be available at `http://localhost:8000`

## Testing Endpoints

### Hello World
```bash
curl http://localhost:8000/
```

Expected response:
```json
{"message": "Hello World"}
```

### Health Check
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2026-02-09T10:30:00.123456"
}
```

## Interactive API Documentation

FastAPI provides automatic interactive API documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Database Management

### Check Docker Container Status
```bash
docker ps
```

### Stop Database
```bash
docker stop interview-postgres
```

### Start Existing Database
```bash
docker start interview-postgres
```

### Remove Database Container
```bash
docker rm -f interview-postgres
```

## Project Structure

```
project/
├── src/
│   ├── __init__.py      # Makes src a Python package
│   ├── main.py          # FastAPI application with endpoints
│   ├── database.py      # DatabaseService class for connection management
│   ├── models.py        # SQLAlchemy models
│   └── schemas.py       # Pydantic schemas for request/response
├── pyproject.toml       # Project metadata and dependencies
├── uv.lock              # Lock file (auto-generated)
├── .env                 # Environment variables (not in git)
├── .env.example         # Example environment variables template
├── .gitignore           # Git ignore rules
├── AGENTS.md            # Interview guidelines and best practices
└── README.md            # This file
```

## Environment Variables

Create a `.env` file with:

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/testdb
ENVIRONMENT=development
```

## Notes

- Database tables are automatically created on application startup
- Health check endpoint writes a record to verify full database connectivity
- All variable names use full words (no acronyms) per coding standards
- Code is intentionally simple and straightforward for interview clarity

## Troubleshooting

### Database Connection Fails
1. Verify PostgreSQL container is running: `docker ps`
2. Check container logs: `docker logs interview-postgres`
3. Verify connection string in .env matches container configuration

### Port Already in Use
1. Find what's using port 5432: `netstat -ano | findstr :5432`
2. Remove existing container: `docker rm -f interview-postgres`
3. Create new container: See "Start PostgreSQL Database" section

### Module Import Errors
1. Ensure virtual environment is activated
2. Reinstall dependencies: `uv sync` or `uv pip install -e .`
3. Check Python version: `python --version` (should be 3.10+)

### API Not Starting
1. Check port 8000 is available
2. Verify all syntax in src/main.py, src/models.py, src/schemas.py, src/database.py
3. Ensure src/__init__.py exists (makes src a Python package)
4. Check database connection before running app
