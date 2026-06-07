from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.database import get_db
from ..models.storyboard import Storyboard
from .schemas import StoryboardResponse

router = APIRouter(prefix="/projects/{project_id}/storyboards", tags=["storyboards"])


@router.get("/latest", response_model=StoryboardResponse)
async def get_latest_storyboard(project_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Storyboard).where(Storyboard.project_id == project_id).order_by(Storyboard.created_at.desc()).limit(1)
    )
    sb = result.scalar_one_or_none()
    if not sb:
        raise HTTPException(status_code=404, detail="分镜不存在")
    return sb


@router.get("/{storyboard_id}", response_model=StoryboardResponse)
async def get_storyboard(project_id: str, storyboard_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Storyboard).where(Storyboard.id == storyboard_id, Storyboard.project_id == project_id)
    )
    sb = result.scalar_one_or_none()
    if not sb:
        raise HTTPException(status_code=404, detail="分镜不存在")
    return sb


@router.get("/", response_model=list[StoryboardResponse])
async def list_storyboards(project_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Storyboard).where(Storyboard.project_id == project_id).order_by(Storyboard.created_at.desc())
    )
    return result.scalars().all()
