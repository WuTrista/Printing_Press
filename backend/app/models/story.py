import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, Integer, Boolean, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from .base import Base


class Story(Base):
    __tablename__ = "stories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    version = Column(Integer, nullable=False, default=1)
    world_setting = Column(JSONB, nullable=False, default={})
    characters = Column(JSONB, nullable=False, default=[])
    outline = Column(JSONB, nullable=False, default=[])
    plot_nodes = Column(JSONB, nullable=False, default=[])
    full_story = Column(Text, nullable=False, default="")
    emotional_curve = Column(JSONB, nullable=False, default=[])
    hooks = Column(JSONB, nullable=False, default=[])
    rhythm_optimized = Column(Boolean, nullable=False, default=False)
    status = Column(String(20), nullable=False, default="draft")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    project = relationship("Project", back_populates="stories")
