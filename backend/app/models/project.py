import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, DateTime, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from .base import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    theme = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    target_audience = Column(String(100), nullable=True)
    style = Column(String(100), nullable=True)
    selling_point = Column(Text, nullable=True)
    status = Column(String(30), nullable=False, default="draft")
    metadata_ = Column("metadata", JSONB, default={})
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    stories = relationship("Story", back_populates="project", order_by="Story.created_at.desc()")
    storyboards = relationship("Storyboard", back_populates="project")
    reviews = relationship("Review", back_populates="project")
