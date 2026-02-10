from datetime import datetime
from pydantic import BaseModel


class HelloWorldResponse(BaseModel):
    message: str


class HealthCheckResponse(BaseModel):
    status: str
    database: str
    timestamp: datetime

    class Config:
        from_attributes = True


class JobCreate(BaseModel):
    title: str
    description: str
    required_skills: str


class JobResponse(BaseModel):
    id: int
    title: str
    description: str
    required_skills: str
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicantCreate(BaseModel):
    name: str
    email: str
    resume_text: str


class ApplicantResponse(BaseModel):
    id: int
    name: str
    email: str
    resume_text: str
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicationCreate(BaseModel):
    job_id: int
    applicant_id: int


class ApplicationResponse(BaseModel):
    id: int
    job_id: int
    applicant_id: int
    ai_match_score: int
    ai_feedback: str
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicationDetailResponse(BaseModel):
    id: int
    ai_match_score: int
    ai_feedback: str
    created_at: datetime
    job: JobResponse
    applicant: ApplicantResponse

    class Config:
        from_attributes = True
