from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String

from database import DatabaseService


class HealthCheck(DatabaseService.Base):
    __tablename__ = "health_checks"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(String, nullable=False)
    checked_at = Column(DateTime, default=datetime.utcnow, nullable=False)
