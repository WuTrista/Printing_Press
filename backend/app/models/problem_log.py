import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector

from .base import Base


class ProblemLog(Base):
    __tablename__ = "problem_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    stage = Column(String(30), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(String(10), nullable=False, default="medium")
    resolved = Column(Boolean, nullable=False, default=False)
    resolution = Column(Text, nullable=True)
    embedding = Column(Vector(512), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
