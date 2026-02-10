# Fiverr Backend Interview - Agent Guidelines

## CRITICAL: Python Environment Management
**ALWAYS use `uv` for Python virtual environment management - NEVER use pip or venv directly**

### Environment Setup Commands
```bash
# Create virtual environment with uv
uv venv

# Activate virtual environment
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# Add packages with uv (recommended - updates pyproject.toml)
uv add <package-name>

# Or install directly with uv pip
uv pip install <package-name>

# Sync dependencies from pyproject.toml
uv sync
```

---

## Pre-Interview Checklist ✓

### 1. Database Setup (Use Docker)
```bash
# PostgreSQL (RECOMMENDED)
docker run --name interview-postgres -e POSTGRES_PASSWORD=password -e POSTGRES_DB=testdb -p 5432:5432 -d postgres:15

# MySQL Alternative
docker run --name interview-mysql -e MYSQL_ROOT_PASSWORD=password -e MYSQL_DATABASE=testdb -p 3306:3306 -d mysql:8

# MongoDB Alternative
docker run --name interview-mongo -p 27017:27017 -d mongo:7

# Redis (for caching/queue tasks)
docker run --name interview-redis -p 6379:6379 -d redis:7
```

### 2. Configuration Setup (Optional)

**Create `config.yaml` in project root:**
```yaml
application:
  name: "Event Registration API"
  version: "1.0.0"
  environment: "development"
  debug: true

server:
  host: "0.0.0.0"
  port: 8000

database:
  url: "postgresql://postgres:password@localhost:5432/testdb"
  pool_pre_ping: true
  echo: false
  pool_size: 5
  max_overflow: 10

logging:
  level: "INFO"
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
```

**Create `src/config.py`:**
```python
import os
from pathlib import Path
from typing import Any
import yaml


def load_config() -> dict[str, Any]:
    config_path = Path(__file__).parent.parent / "config.yaml"
    with open(config_path, "r") as file:
        return yaml.safe_load(file)


config = load_config()


def get_database_url() -> str:
    return os.getenv("DATABASE_URL") or config["database"]["url"]
```

### 3. Hello World API Template (Test BEFORE Interview!)

**FastAPI Template (Python):**

**File: `src/main.py`**
```python
from fastapi import FastAPI
from sqlalchemy import text

from database import DatabaseService

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "Hello World"}


@app.get("/health")
def health_check():
    try:
        with DatabaseService.engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "healthy", "database": "connected"}
    except Exception as error:
        return {"status": "unhealthy", "error": str(error)}


# Run with: uvicorn src.main:app --reload
```

### 4. Git Repository Setup
```bash
# Initialize repository
git init
git add .
git commit -m "Initial commit: Hello World API"

# Create GitHub repo and push
git remote add origin <your-repo-url>
git branch -M main
git push -u origin main
```

---

## During Interview: Efficiency Guidelines

### Time Management (90 minutes total)
- **0-5 min:** Understand requirements, ask clarifying questions
- **5-15 min:** Design API structure, database schema
- **15-60 min:** Implementation (core functionality)
- **60-75 min:** Testing with Postman/cURL
- **75-85 min:** Error handling, edge cases
- **85-90 min:** Final commit, share repository

### Task Prioritization
1. **GET endpoints first** - easiest to implement and test
2. **POST endpoints** - core CRUD functionality
3. **PUT/PATCH endpoints** - updates
4. **DELETE endpoints** - if time permits
5. **Validation & error handling** - add as you go
6. **Advanced features** - only if ahead of schedule

---

## Claude Code Instructions

### When Starting a New Feature
1. **Read existing code first** - don't guess implementations
2. **Use database migrations** - don't manually edit DB schema
3. **Test endpoints immediately** after creating them
4. **Commit frequently** - after each working feature

### Code Style Preferences

**🚨 CRITICAL: Simplicity is the #1 priority - this is EXTREMELY important! 🚨**

- **ABSOLUTELY NO over-engineering** - simple, straightforward code ALWAYS wins over clever/complex solutions
- **Simple AND efficient** - code must be both easy to understand AND performant
- **NO acronyms in code** - ALWAYS use full words (examples below)
- **Clear, full-word variable names** - `user_repository` NOT `usr_repo`, `database_session` NOT `db_sess`
- **Keep files small** - each file should be ~100 lines max; if longer, split into multiple focused files (e.g. separate services per resource)
- **RESTful conventions** - standard HTTP methods and status codes
- **Type hints** (Python) - use them for clarity
- **Error messages** - descriptive and helpful
- **NO comments or docstrings** - only add them if the code logic is truly complex and cannot be understood otherwise
- **Logging** - add logs in critical places when developing (e.g. request start/end, errors, important state changes, database operations) to aid debugging and observability
- **Import specific classes** - import specific classes from modules, not the module itself (e.g. `from models import Event, Participant` NOT `import models`)

**Naming Examples:**
```python
# ✅ EXCELLENT - Full words, clear, simple
def create_user(user_data: dict, database_session: Session) -> User:
    new_user = User(**user_data)
    database_session.add(new_user)
    database_session.commit()
    return new_user

# ❌ WRONG - Acronyms and abbreviations
def create_usr(usr_data: dict, db_sess: Session) -> User:
    new_usr = User(**usr_data)
    db_sess.add(new_usr)
    db_sess.commit()
    return new_usr
```

**Import Examples:**
```python
# ✅ EXCELLENT - Import specific classes, explicit and clear
from models import Event, Participant, Registration, RegistrationStatus
from schemas import EventCreate, ParticipantCreate

event = Event(title="Workshop", max_participants=30)
if registration.status == RegistrationStatus.confirmed:
    ...

# ❌ WRONG - Import entire module
import models
import schemas

event = models.Event(title="Workshop", max_participants=30)
if registration.status == models.RegistrationStatus.confirmed:
    ...
```

### Common Backend Patterns

#### Database Connection (SQLAlchemy)
**File: `src/database.py`**
```python
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()


class DatabaseService:
    DEFAULT_DATABASE_URL = "postgresql://postgres:password@localhost:5432/testdb"
    DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)

    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
        echo=False,
    )

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()

    @staticmethod
    def get_session():
        session = DatabaseService.SessionLocal()
        try:
            yield session
        finally:
            session.close()
```

#### Model Example
**File: `src/models.py`**
```python
from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from database import DatabaseService


class User(DatabaseService.Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
```

#### CRUD Endpoint Pattern
**File: `src/main.py`**
```python
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session

from database import DatabaseService
from models import User
from schemas import UserCreate


@app.post("/users")
def create_user(user: UserCreate, database_session: Session = Depends(DatabaseService.get_session)):
    new_user = User(**user.dict())
    database_session.add(new_user)
    database_session.commit()
    database_session.refresh(new_user)
    return new_user


@app.get("/users/{user_id}")
def get_user(user_id: int, database_session: Session = Depends(DatabaseService.get_session)):
    user = database_session.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user
```

---

## Quick Reference Commands

### Docker Management
```bash
# Check running containers
docker ps

# Stop container
docker stop interview-postgres

# Start existing container
docker start interview-postgres

# View logs
docker logs interview-postgres

# Remove container
docker rm -f interview-postgres
```

### Testing with cURL
```bash
# GET request
curl http://localhost:8000/users

# POST request
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{"name":"John","email":"john@example.com"}'

# PUT request
curl -X PUT http://localhost:8000/users/1 \
  -H "Content-Type: application/json" \
  -d '{"name":"Jane"}'

# DELETE request
curl -X DELETE http://localhost:8000/users/1
```

### Git Workflow
```bash
# Stage all changes
git add .

# Commit with descriptive message
git commit -m "feat: add user CRUD endpoints"

# Push to GitHub
git push origin main
```

---

## Common Packages (Install with uv)

**IMPORTANT: Always use exact versions (`==`) in `pyproject.toml` for reproducible builds!**

### FastAPI Stack
```bash
uv add fastapi uvicorn sqlalchemy psycopg2-binary pydantic python-dotenv pyyaml
```

**Example `pyproject.toml` dependencies:**
```toml
dependencies = [
    "fastapi==0.128.5",
    "uvicorn==0.40.0",
    "sqlalchemy==2.0.46",
    "psycopg2-binary==2.9.11",
    "pydantic==2.12.5",
    "python-dotenv==1.2.1",
    "pyyaml==6.0.2",
]

[project.optional-dependencies]
dev = [
    "pytest==9.0.2",
    "httpx==0.28.1",
    "ruff==0.8.0",
]
```

### Flask Stack
```bash
uv add flask flask-sqlalchemy psycopg2-binary python-dotenv
```

### Database Drivers
```bash
# PostgreSQL
uv add psycopg2-binary

# MySQL
uv add pymysql

# MongoDB
uv add pymongo motor

# Redis
uv add redis
```

### Development Tools (Testing, Linting)
```bash
# Add to dev dependencies
uv add --dev pytest httpx ruff
```

**Run quality checks:**
```bash
# Run tests
uv run pytest

# Check code style (linter)
uv run ruff check src/ tests/

# Check and auto-fix issues
uv run ruff check --fix src/ tests/
```

---

## Red Flags to Avoid

❌ **Don't do this:**
- Use `pip` directly (use `uv` instead)
- Skip database connection testing
- Write all code then test at the end
- Forget to commit code regularly
- **Over-engineer with unnecessary abstractions, complexity, or "clever" solutions**
- **Use acronyms or abbreviations in variable/function names (db, usr, repo, sess, etc.)**
- **Create large monolithic files** - split code into focused ~100 line files instead
- Spend time on fancy features before core CRUD works
- Leave hardcoded credentials in code
- Add comments or docstrings unless absolutely necessary for understanding complex logic

✅ **Do this:**
- Use `uv venv` and `uv add` (or `uv pip install`)
- Use `pyproject.toml` for dependency management
- Organize code in `src/` folder with `tests/` folder
- Test database connection immediately
- Test each endpoint as you build it
- Commit after each working feature
- **Keep code SIMPLE, readable, and efficient - no complexity!**
- **Use FULL WORDS in all variable/function names (database, user, repository, session)**
- **Keep files small and focused** - split into separate files when approaching ~100 lines
- **Add logs in critical places** (errors, key operations, request flow) for debugging and observability
- Focus on CRUD fundamentals first
- Use environment variables for config
- Write self-documenting code with clear, descriptive names

---

## Emergency Troubleshooting

### Database Connection Issues
1. Check Docker container is running: `docker ps`
2. Verify port is not in use: `netstat -ano | findstr :5432` (Windows)
3. Test connection with psql/mysql client
4. Check connection string format

### Import/Module Errors
1. Verify virtual environment is activated
2. Check package is installed: `uv pip list`
3. Reinstall if needed: `uv add <package>` or `uv sync`

### API Not Starting
1. Check port 8000 is available
2. Look for syntax errors in code
3. Verify all imports are correct
4. Ensure running with correct command: `uv run uvicorn src.main:app --reload`
5. Check that `src/__init__.py` exists (makes src a Python package)

---

## Final Checklist Before Submitting

- [ ] All CRUD endpoints working
- [ ] Code is SIMPLE and readable (no over-engineering or complexity)
- [ ] Logs added in critical places (errors, key operations, request flow)
- [ ] All variables/functions use FULL WORDS (no acronyms like db, usr, etc.)
- [ ] Database schema is clean and normalized
- [ ] Error handling for common cases (404, 400, 500)
- [ ] Code is committed and pushed to GitHub
- [ ] README.md has setup instructions
- [ ] No sensitive data (passwords, keys) in code
- [ ] API can be tested with Postman/cURL
- [ ] Health check endpoint works

---

## Pro Tips

1. **SIMPLICITY WINS** - the simplest working solution is always better than a complex one
2. **Start with the database** - schema design drives everything
3. **Use Pydantic models** - automatic validation saves time
4. **Keep responses consistent** - same JSON structure across endpoints
5. **Status codes matter** - 200 success, 201 created, 404 not found, 400 bad request
6. **If stuck, simplify** - working simple solution beats broken complex one
7. **Full words only** - `database_session` not `db_sess`, `user_repository` not `usr_repo`
8. **Read error messages** - Claude Code will help, but understand the errors
9. **Don't panic on errors** - debugging is part of the test

---

## Example Project Structure
```
project/
├── src/
│   ├── __init__.py
│   ├── main.py          # FastAPI app entry point
│   ├── models.py        # SQLAlchemy models
│   ├── schemas.py       # Pydantic schemas
│   ├── database.py      # Database connection
│   ├── config.py        # Configuration loader (optional)
│   └── services/        # Business logic (optional)
│       └── __init__.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py      # Pytest fixtures
│   └── test_main.py     # Tests
├── pyproject.toml       # Project metadata & dependencies
├── uv.lock              # Lock file (auto-generated)
├── config.yaml          # Application config (optional)
├── .env                 # Environment variables (add to .gitignore!)
├── .gitignore           # Git ignore file
└── README.md            # Setup instructions
```

**Run application:**
```bash
# Development mode with auto-reload
uv run uvicorn src.main:app --reload

# Production mode
uv run uvicorn src.main:app --host 0.0.0.0 --port 8000
```

**Run tests:**
```bash
uv run pytest
uv run pytest -v  # Verbose mode
uv run pytest tests/test_main.py  # Specific test file
```

---

**Remember: The interview tests your ability to build functional backend APIs quickly using AI tools. Focus on working code over perfect code. Good luck! 🚀**
