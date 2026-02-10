import logging
from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from .ai_service import AIResumeScorer
from .database import DatabaseService
from .models import Applicant, Application, HealthCheck, Job
from .schemas import (
    ApplicationCreate,
    ApplicationDetailResponse,
    ApplicationResponse,
    ApplicantCreate,
    ApplicantResponse,
    HealthCheckResponse,
    HelloWorldResponse,
    JobCreate,
    JobResponse,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

ai_scorer = AIResumeScorer()


@asynccontextmanager
async def lifespan(app: FastAPI):
    DatabaseService.Base.metadata.create_all(bind=DatabaseService.engine)
    yield


app = FastAPI(title="Smart Job Board API", version="1.0.0", lifespan=lifespan)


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


@app.post(
    "/jobs",
    response_model=JobResponse,
    status_code=201,
    summary="Create a new job posting"
)
def create_job(
    job: JobCreate,
    database_session: Session = Depends(DatabaseService.get_session),
):
    logger.info(f"Creating job: {job.title}")
    try:
        new_job = Job(**job.model_dump())
        database_session.add(new_job)
        database_session.commit()
        database_session.refresh(new_job)
        logger.info(f"Job created successfully: id={new_job.id}")
        return new_job
    except Exception as error:
        logger.error(f"Failed to create job: {str(error)}")
        database_session.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create job: {str(error)}")


@app.post(
    "/applicants",
    response_model=ApplicantResponse,
    status_code=201,
    summary="Register a new applicant"
)
def create_applicant(
    applicant: ApplicantCreate,
    database_session: Session = Depends(DatabaseService.get_session),
):
    logger.info(f"Creating applicant: {applicant.email}")
    try:
        existing = (
            database_session.query(Applicant)
            .filter(Applicant.email == applicant.email)
            .first()
        )
        if existing:
            database_session.rollback()
            raise HTTPException(status_code=400, detail="Email already registered")

        new_applicant = Applicant(**applicant.model_dump())
        database_session.add(new_applicant)
        database_session.commit()
        database_session.refresh(new_applicant)
        logger.info(f"Applicant created successfully: id={new_applicant.id}")
        return new_applicant
    except HTTPException:
        raise
    except Exception as error:
        logger.error(f"Failed to create applicant: {str(error)}")
        database_session.rollback()
        raise HTTPException(
            status_code=500, detail=f"Failed to create applicant: {str(error)}"
        )


@app.post(
    "/applications",
    response_model=ApplicationResponse,
    status_code=201,
    summary="Submit application with AI resume scoring"
)
def create_application(
    application: ApplicationCreate,
    database_session: Session = Depends(DatabaseService.get_session),
):
    logger.info(
        f"Creating application: job_id={application.job_id}, applicant_id={application.applicant_id}"
    )
    try:
        job = database_session.query(Job).filter(Job.id == application.job_id).first()
        if not job:
            database_session.rollback()
            raise HTTPException(status_code=404, detail="Job not found")

        applicant = (
            database_session.query(Applicant)
            .filter(Applicant.id == application.applicant_id)
            .first()
        )
        if not applicant:
            database_session.rollback()
            raise HTTPException(status_code=404, detail="Applicant not found")

        existing_application = (
            database_session.query(Application)
            .filter(
                Application.job_id == application.job_id,
                Application.applicant_id == application.applicant_id,
            )
            .first()
        )
        if existing_application:
            database_session.rollback()
            raise HTTPException(
                status_code=400, detail="Application already exists for this job"
            )

        score, feedback = ai_scorer.score_resume(
            resume_text=applicant.resume_text,
            job_description=job.description,
            required_skills=job.required_skills,
        )

        new_application = Application(
            job_id=application.job_id,
            applicant_id=application.applicant_id,
            ai_match_score=score,
            ai_feedback=feedback,
        )
        database_session.add(new_application)
        database_session.commit()
        database_session.refresh(new_application)

        logger.info(f"Application created successfully: id={new_application.id}, score={score}")
        return new_application

    except HTTPException:
        raise
    except Exception as error:
        logger.error(f"Failed to create application: {str(error)}")
        database_session.rollback()
        raise HTTPException(
            status_code=500, detail=f"Failed to create application: {str(error)}"
        )


@app.get(
    "/jobs/{job_id}/applications",
    response_model=list[ApplicationDetailResponse],
    summary="Get applications for a job with score filtering"
)
def get_job_applications(
    job_id: int,
    min_score: int = Query(default=0, ge=0, le=100),
    database_session: Session = Depends(DatabaseService.get_session),
):
    logger.info(f"Fetching applications for job_id={job_id}, min_score={min_score}")
    try:
        job = database_session.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        applications = (
            database_session.query(Application)
            .filter(
                Application.job_id == job_id,
                Application.ai_match_score >= min_score,
            )
            .order_by(Application.ai_match_score.desc())
            .all()
        )

        logger.info(f"Found {len(applications)} applications meeting criteria")
        return applications

    except HTTPException:
        raise
    except Exception as error:
        logger.error(f"Failed to fetch applications: {str(error)}")
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch applications: {str(error)}"
        )


@app.get(
    "/applications/{application_id}",
    response_model=ApplicationDetailResponse,
    summary="Get application details with AI feedback"
)
def get_application(
    application_id: int,
    database_session: Session = Depends(DatabaseService.get_session),
):
    logger.info(f"Fetching application: id={application_id}")
    try:
        application = (
            database_session.query(Application)
            .filter(Application.id == application_id)
            .first()
        )
        if not application:
            raise HTTPException(status_code=404, detail="Application not found")

        return application

    except HTTPException:
        raise
    except Exception as error:
        logger.error(f"Failed to fetch application: {str(error)}")
        raise HTTPException(
            status_code=500, detail=f"Failed to fetch application: {str(error)}"
        )
