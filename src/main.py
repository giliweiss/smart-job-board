from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import DatabaseService
from models import HealthCheck
from schemas import HelloWorldResponse, HealthCheckResponse

app = FastAPI(title="Interview Prep API", version="1.0.0")


@app.on_event("startup")
def startup_event():
    DatabaseService.Base.metadata.create_all(bind=DatabaseService.engine)


@app.get("/", response_model=HelloWorldResponse)
def read_root():
    return {"message": "Hello World"}


@app.get("/health", response_model=HealthCheckResponse)
def health_check(database_session: Session = Depends(DatabaseService.get_session)):
    try:
        result = database_session.execute(text("SELECT 1"))
        result.fetchone()

        health_record = HealthCheck(
            status="healthy",
            checked_at=datetime.utcnow()
        )
        database_session.add(health_record)
        database_session.commit()
        database_session.refresh(health_record)

        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": health_record.checked_at
        }
    except Exception as error:
        database_session.rollback()
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {str(error)}"
        )
