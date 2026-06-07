from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.database import get_db
from ..models.project import Project
from ..models.story import Story
from ..models.storyboard import Storyboard
from ..models.review import Review
from ..workflow.graph import get_graph
from .schemas import ConfirmRequest, WorkflowStatusResponse, StoryResponse, StoryboardResponse, ReviewResponse

router = APIRouter(prefix="/projects/{project_id}/workflow", tags=["workflow"])


@router.post("/start")
async def start_workflow(project_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    graph = await get_graph()
    config = {"configurable": {"thread_id": project_id}}

    initial_state = {
        "project_id": project_id,
        "theme": project.theme,
        "description": project.description or "",
        "retry_count": 0,
    }

    try:
        await graph.ainvoke(initial_state, config)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"工作流启动失败: {str(e)}")

    status = await _get_workflow_status(project_id, db)
    return status


@router.get("/status", response_model=WorkflowStatusResponse)
async def get_workflow_status(project_id: str, db: AsyncSession = Depends(get_db)):
    return await _get_workflow_status(project_id, db)


@router.post("/confirm")
async def confirm_workflow(project_id: str, body: ConfirmRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")

    graph = await get_graph()
    config = {"configurable": {"thread_id": project_id}}

    # Get current state
    try:
        current_state = await graph.aget_state(config)
    except Exception:
        raise HTTPException(status_code=500, detail="无法获取工作流状态")

    retry_count = 0
    if current_state and current_state.values:
        retry_count = current_state.values.get("retry_count", 0)
        if body.decision == "reject":
            retry_count += 1

    update = {
        "human_decision": body.decision,
        "human_modifications": body.modifications,
        "human_edited_content": body.edited_content,
        "retry_count": retry_count,
    }

    try:
        await graph.aupdate_state(config, update)
        await graph.ainvoke(None, config)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"工作流恢复失败: {str(e)}")

    return await _get_workflow_status(project_id, db)


async def _get_workflow_status(project_id: str, db: AsyncSession) -> WorkflowStatusResponse:
    # Expire all cached objects so subsequent queries hit the database,
    # otherwise nodes writing through separate sessions are invisible.
    db.expire_all()
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()

    # Get latest story
    story_result = await db.execute(
        select(Story).where(Story.project_id == project_id).order_by(Story.created_at.desc()).limit(1)
    )
    latest_story = story_result.scalar_one_or_none()

    # Get latest storyboard
    sb_result = await db.execute(
        select(Storyboard).where(Storyboard.project_id == project_id).order_by(Storyboard.created_at.desc()).limit(1)
    )
    latest_sb = sb_result.scalar_one_or_none()

    # Get latest reviews
    story_review = None
    sb_review = None
    if latest_story:
        review_result = await db.execute(
            select(Review).where(
                Review.target_type == "story",
                Review.target_id == str(latest_story.id),
            ).order_by(Review.created_at.desc()).limit(1)
        )
        sr = review_result.scalar_one_or_none()
        if sr:
            story_review = ReviewResponse.model_validate(sr)

    if latest_sb:
        review_result = await db.execute(
            select(Review).where(
                Review.target_type == "storyboard",
                Review.target_id == str(latest_sb.id),
            ).order_by(Review.created_at.desc()).limit(1)
        )
        sbr = review_result.scalar_one_or_none()
        if sbr:
            sb_review = ReviewResponse.model_validate(sbr)

    current_state = project.status if project else "draft"
    is_waiting = current_state in ("story_review", "storyboard_review")
    human_node = "story" if current_state == "story_review" else ("storyboard" if current_state == "storyboard_review" else None)

    return WorkflowStatusResponse(
        project_id=project_id,
        current_state=current_state,
        is_waiting_for_human=is_waiting,
        human_node=human_node,
        latest_story=StoryResponse.model_validate(latest_story) if latest_story else None,
        latest_storyboard=StoryboardResponse.model_validate(latest_sb) if latest_sb else None,
        latest_story_review=story_review,
        latest_storyboard_review=sb_review,
        history=[],
    )
