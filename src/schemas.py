from pydantic import BaseModel
from datetime import datetime


class HelloWorldResponse(BaseModel):
    message: str


class HealthCheckResponse(BaseModel):
    status: str
    database: str
    timestamp: datetime

    class Config:
        from_attributes = True
