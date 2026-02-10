from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class HelloWorldResponse(BaseModel):
    message: str


class HealthCheckResponse(BaseModel):
    status: str
    database: str
    timestamp: datetime

    class Config:
        from_attributes = True


class JobCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=10, max_length=5000)
    required_skills: str = Field(..., min_length=1, max_length=1000)


class JobResponse(BaseModel):
    id: int
    title: str
    description: str
    required_skills: str
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicantCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    resume_text: str = Field(..., min_length=10, max_length=10000)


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
