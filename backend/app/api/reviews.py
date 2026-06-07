from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..db.database import get_db
from ..models.review import Review
from .schemas import ReviewResponse

router = APIRouter(prefix="/projects/{project_id}/reviews", tags=["reviews"])


@router.get("/", response_model=list[ReviewResponse])
async def list_reviews(project_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Review).where(Review.project_id == project_id).order_by(Review.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{review_id}", response_model=ReviewResponse)
async def get_review(project_id: str, review_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Review).where(Review.id == review_id, Review.project_id == project_id)
    )
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(status_code=404, detail="评审记录不存在")
    return review
