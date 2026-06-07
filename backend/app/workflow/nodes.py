import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..agents.theme_agent import ThemeAgent
from ..agents.story_agent import StoryAgent
from ..agents.storyboard_agent import StoryboardAgent
from ..agents.video_agent import VideoAgent
from ..agents.review_agent import ReviewAgent
from ..llm.client import LLMClient
from ..models.project import Project
from ..models.story import Story
from ..models.storyboard import Storyboard
from ..models.review import Review
from ..db.database import async_session_factory
from .state import WorkflowState

llm_client = LLMClient()
theme_agent = ThemeAgent(llm_client)
story_agent = StoryAgent(llm_client)
storyboard_agent = StoryboardAgent(llm_client)
video_agent = VideoAgent(llm_client)
review_agent = ReviewAgent(llm_client)


async def init_theme_node(state: WorkflowState) -> dict[str, Any]:
    theme_result = await theme_agent.execute(dict(state))
    if theme_result.get("error"):
        return {"error": theme_result["error"]}

    async with async_session_factory() as db:
        project_id = state.get("project_id")
        async with db.begin():
            result = await db.execute(select(Project).where(Project.id == project_id))
            project = result.scalar_one_or_none()
            if project:
                project.theme = theme_result["theme"]
                project.description = state.get("description", "")
                project.style = theme_result.get("style", "")
                project.selling_point = theme_result.get("selling_point", "")
                project.target_audience = theme_result.get("target_audience", "")
                project.status = "story_generating"
                project.updated_at = datetime.utcnow()

    return {
        **theme_result,
        "retry_count": state.get("retry_count", 0),
    }


async def generate_story_node(state: WorkflowState) -> dict[str, Any]:
    retry_count = state.get("retry_count", 0)

    story_result = await story_agent.execute(dict(state))
    if story_result.get("error"):
        return {"error": story_result["error"]}

    # Auto-review the story
    review_state = {**dict(state), **story_result, "review_target": "story"}
    review_result = await review_agent.execute(review_state)

    project_id = state.get("project_id")
    story_id = str(uuid.uuid4())

    async with async_session_factory() as db:
        async with db.begin():
            # Get latest version
            result = await db.execute(
                select(Story).where(Story.project_id == project_id).order_by(Story.version.desc()).limit(1)
            )
            latest = result.scalar_one_or_none()
            version = (latest.version + 1) if latest else 1

            story = Story(
                id=story_id,
                project_id=project_id,
                version=version,
                world_setting=story_result.get("world_setting", {}),
                characters=story_result.get("characters", []),
                outline=story_result.get("outline", []),
                plot_nodes=story_result.get("plot_nodes", []),
                full_story=story_result["full_story"],
                emotional_curve=story_result.get("emotional_curve", []),
                hooks=story_result.get("hooks", []),
                rhythm_optimized=story_result.get("rhythm_optimized", False),
                status="draft",
            )
            db.add(story)

            review = Review(
                id=str(uuid.uuid4()),
                project_id=project_id,
                target_type="story",
                target_id=story_id,
                score=review_result.get("overall_score", 0),
                problems=review_result.get("problems", []),
                suggestions=review_result.get("suggestions", []),
                origin="auto",
                rule_results=review_result.get("rule_results", {}),
            )
            db.add(review)

            # Update project status
            result = await db.execute(select(Project).where(Project.id == project_id))
            project = result.scalar_one_or_none()
            if project:
                project.status = "story_review"
                project.updated_at = datetime.utcnow()

    return {
        **story_result,
        "story_id": story_id,
        "story_review": review_result,
        "retry_count": retry_count,
    }


async def human_story_review_node(state: WorkflowState) -> dict[str, Any]:
    decision = state.get("human_decision", "approve")
    return {
        "human_decision": decision,
        "retry_count": state.get("retry_count", 0),
    }


async def generate_storyboard_node(state: WorkflowState) -> dict[str, Any]:
    sb_result = await storyboard_agent.execute(dict(state))
    if sb_result.get("error"):
        return {"error": sb_result["error"]}

    # Auto-review the storyboard
    review_state = {**dict(state), **sb_result, "review_target": "storyboard"}
    review_result = await review_agent.execute(review_state)

    project_id = state.get("project_id")
    story_id = state.get("story_id", "")
    sb_id = str(uuid.uuid4())

    async with async_session_factory() as db:
        async with db.begin():
            result = await db.execute(
                select(Storyboard).where(Storyboard.project_id == project_id).order_by(Storyboard.version.desc()).limit(1)
            )
            latest = result.scalar_one_or_none()
            version = (latest.version + 1) if latest else 1

            sb = Storyboard(
                id=sb_id,
                project_id=project_id,
                story_id=story_id,
                version=version,
                shots=sb_result.get("shots", []),
                total_duration=sb_result.get("total_duration", 0),
                status="draft",
            )
            db.add(sb)

            review = Review(
                id=str(uuid.uuid4()),
                project_id=project_id,
                target_type="storyboard",
                target_id=sb_id,
                score=review_result.get("overall_score", 0),
                problems=review_result.get("problems", []),
                suggestions=review_result.get("suggestions", []),
                origin="auto",
                rule_results=review_result.get("rule_results", {}),
            )
            db.add(review)

            result = await db.execute(select(Project).where(Project.id == project_id))
            project = result.scalar_one_or_none()
            if project:
                project.status = "storyboard_review"
                project.updated_at = datetime.utcnow()

    return {
        **sb_result,
        "storyboard_id": sb_id,
        "storyboard_review": review_result,
    }


async def human_storyboard_review_node(state: WorkflowState) -> dict[str, Any]:
    decision = state.get("human_decision", "approve")
    return {
        "human_decision": decision,
    }


async def generate_video_stub_node(state: WorkflowState) -> dict[str, Any]:
    video_result = await video_agent.execute(dict(state))

    async with async_session_factory() as db:
        async with db.begin():
            result = await db.execute(select(Project).where(Project.id == state.get("project_id")))
            project = result.scalar_one_or_none()
            if project:
                project.status = "completed"
                project.updated_at = datetime.utcnow()

    return video_result


async def complete_node(state: WorkflowState) -> dict[str, Any]:
    return {"error": None}
