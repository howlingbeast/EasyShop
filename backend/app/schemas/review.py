# app/schemas/review.py
from typing import Optional, Dict
from datetime import datetime
from pydantic import BaseModel, Field


class ReviewBase(BaseModel):
    product_id: int
    rating: int = Field(ge=1, le=5, description="评分 1-5")
    content: Optional[str] = None


class ReviewCreate(ReviewBase):
    order_id: Optional[int] = None


class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(default=None, ge=1, le=5)
    content: Optional[str] = None


class ReviewUserInfo(BaseModel):
    id: int
    username: str
    full_name: Optional[str] = None

    model_config = {"from_attributes": True}


class ReviewResponse(ReviewBase):
    id: int
    user_id: int
    order_id: Optional[int] = None
    created_at: datetime
    user: Optional[ReviewUserInfo] = None

    model_config = {"from_attributes": True}


class ProductReviewStats(BaseModel):
    """商品评分统计"""
    total_reviews: int = 0
    avg_rating: float = 0.0
    rating_distribution: Dict[int, int] = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
