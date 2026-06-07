from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.database import get_db
from ..models.story import Story
from .schemas import StoryResponse

router = APIRouter(prefix="/projects/{project_id}/stories", tags=["stories"])


@router.get("/latest", response_model=StoryResponse)
async def get_latest_story(project_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Story).where(Story.project_id == project_id).order_by(Story.created_at.desc()).limit(1)
    )
    story = result.scalar_one_or_none()
    if not story:
        raise HTTPException(status_code=404, detail="故事不存在")
    return story


@router.get("/{story_id}", response_model=StoryResponse)
async def get_story(project_id: str, story_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Story).where(Story.id == story_id, Story.project_id == project_id)
    )
    story = result.scalar_one_or_none()
    if not story:
        raise HTTPException(status_code=404, detail="故事不存在")
    return story


@router.get("/", response_model=list[StoryResponse])
async def list_stories(project_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Story).where(Story.project_id == project_id).order_by(Story.created_at.desc())
    )
    return result.scalars().all()
