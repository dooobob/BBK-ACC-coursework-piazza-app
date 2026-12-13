from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

import models
import schemas.posts as posts_schemas
from database import get_db
from services import security as security_service

router = APIRouter()

TOPICS = ["Politics", "Health", "Sport", "Tech"]


@router.get(
    "/{topic}/most-active",
    response_model=posts_schemas.PostResponse | list[posts_schemas.PostResponse],
)
def get_most_active(
    topic: str,
    request_user: models.User = Depends(security_service.get_current_user),
    db: Session = Depends(get_db),
):
    timestamp = datetime.now(UTC)

    # validate query string
    if topic not in TOPICS:
        raise HTTPException(status_code=404, detail="Topic not found")

    post = (
        db.query(models.Post)
        .outerjoin(
            models.PostReaction,
            models.Post.id == models.PostReaction.post_id,
        )
        .filter(
            models.Post.topics.contains(f'"{topic}"'),
            models.Post.expires_at > timestamp,
        )
        .group_by(models.Post.id)
        .order_by(
            func.coalesce(func.sum(models.PostReaction.value), 0).desc(),
            models.Post.created_at.desc(),
            models.Post.id.asc(),
        )
        .first()
    )

    if post is None:
        return []
    else:
        return post
