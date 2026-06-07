from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


# ---- Request Schemas ----

class CreateProjectRequest(BaseModel):
    theme: str = Field(..., min_length=1, max_length=500)
    description: str | None = Field(None, max_length=2000)


class ConfirmRequest(BaseModel):
    decision: str = Field(..., pattern="^(approve|reject)$")
    modifications: str | None = Field(None, max_length=2000)
    edited_content: str | None = None


class CreateReviewRequest(BaseModel):
    target_type: str = Field(..., pattern="^(story|storyboard|video)$")
    target_id: UUID
    human_notes: str


# ---- Response Schemas ----

class ProjectResponse(BaseModel):
    id: UUID
    theme: str
    description: str | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectDetailResponse(ProjectResponse):
    target_audience: str | None = None
    style: str | None = None
    selling_point: str | None = None


class ProjectListResponse(BaseModel):
    items: list[ProjectResponse]
    total: int


class StoryResponse(BaseModel):
    id: UUID
    project_id: UUID
    version: int
    world_setting: dict
    characters: list[dict]
    outline: list[dict]
    plot_nodes: list[dict]
    full_story: str
    emotional_curve: list[dict]
    hooks: list[str]
    rhythm_optimized: bool
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class StoryboardResponse(BaseModel):
    id: UUID
    project_id: UUID
    story_id: UUID
    version: int
    shots: list[dict]
    total_duration: int | None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ReviewResponse(BaseModel):
    id: UUID
    project_id: UUID
    target_type: str
    target_id: UUID
    score: int | None
    problems: list[dict]
    suggestions: list[str]
    origin: str
    human_notes: str | None
    rule_results: dict
    created_at: datetime

    model_config = {"from_attributes": True}


class WorkflowStatusResponse(BaseModel):
    project_id: UUID
    current_state: str
    is_waiting_for_human: bool
    human_node: str | None = None
    latest_story: StoryResponse | None = None
    latest_storyboard: StoryboardResponse | None = None
    latest_story_review: ReviewResponse | None = None
    latest_storyboard_review: ReviewResponse | None = None
    history: list[dict] = []


class ErrorResponse(BaseModel):
    detail: str
