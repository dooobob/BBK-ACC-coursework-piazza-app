from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import models
import schemas.posts as posts_schemas
from database import get_db
from services import security as security_service

router = APIRouter()

POST_EXPIRE_MINUTES = 30
TOPICS = ["Politics", "Health", "Sport", "Tech"]
STATUS = ["Live", "Expired"]
REACTIONS = {"like": 1, "dislike": -1}


@router.post("", response_model=posts_schemas.CreatedPostResponse, status_code=201)
def create_post(
    post: posts_schemas.CreatePost,
    request_user: models.User = Depends(security_service.get_current_user),
    db: Session = Depends(get_db),
):
    timestamp = datetime.now(UTC)

    post_data = models.Post(
        title=post.title,
        body=post.body,
        topics=list(post.topics),
        create_user_id=request_user.id,
        created_at=timestamp,
        expires_at=timestamp + timedelta(minutes=POST_EXPIRE_MINUTES),
    )

    db.add(post_data)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    db.refresh(post_data)
    return post_data


@router.get("", response_model=list[posts_schemas.PostListResponse])
def get_posts(
    request_user: models.User = Depends(security_service.get_current_user),
    topic: str | None = Query(default=None),
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    timestamp = datetime.now(UTC)
    query = db.query(models.Post)

    if topic is not None and len(topic) > 0:
        topic = f'"{topic}"'
        query = query.filter(models.Post.topics.contains(topic))

    if status == "Live":
        query = query.filter(models.Post.expires_at > timestamp)
    elif status == "Expired":
        query = query.filter(models.Post.expires_at <= timestamp)

    return query.all()


@router.get("/{post_id}", response_model=posts_schemas.PostResponse)
def get_post(
    post_id: int,
    request_user: models.User = Depends(security_service.get_current_user),
    db: Session = Depends(get_db),
):
    post = db.query(models.Post).filter(models.Post.id == post_id).first()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    return post


@router.put("/{post_id}/reaction", response_model=posts_schemas.ReactPostResponse)
def post_react(
    post_id: int,
    post_reaction: posts_schemas.ReactPost,
    request_user: models.User = Depends(security_service.get_current_user),
    db: Session = Depends(get_db),
):
    timestamp = datetime.now(UTC)

    # Retrieve post and validate authorization
    post = db.query(models.Post).filter(models.Post.id == post_id).first()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    elif post.create_user_id == request_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    # validate expiration
    if timestamp >= post.expires_at.replace(tzinfo=UTC):
        raise HTTPException(status_code=409, detail="Post is expired")

    # Retrieve former reaction
    former_reaction = (
        db.query(models.PostReaction)
        .filter(
            models.PostReaction.post_id == post_id
            and models.PostReaction.react_user_id == request_user.id
        )
        .first()
    )

    new_reaction = models.PostReaction(
        post_id=post_id,
        value=REACTIONS[post_reaction.value],
        react_user_id=request_user.id,
    )

    if former_reaction is None:
        db.add(new_reaction)
    elif former_reaction.value != REACTIONS[post_reaction.value]:
        new_reaction = former_reaction
        new_reaction.value = REACTIONS[post_reaction.value]
        former_reaction.value = new_reaction.value

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

    # Retrieve reaction
    like, dislike = (
        db.query(
            func.count().filter(models.PostReaction.value == REACTIONS["like"]),
            func.count().filter(models.PostReaction.value == REACTIONS["dislike"]),
        )
        .filter(models.PostReaction.post_id == post_id)
        .first()
    )

    return {"post_id": post_id, "like": like, "dislike": dislike}


@router.post(
    "/{post_id}/comments",
    response_model=posts_schemas.CommentPostResponse,
    status_code=201,
)
def post_comment(
    post_id: int,
    post_comment: posts_schemas.CommentPost,
    request_user: models.User = Depends(security_service.get_current_user),
    db: Session = Depends(get_db),
):
    timestamp = datetime.now(UTC)

    # Retrieve post and validate authorization
    post = db.query(models.Post).filter(models.Post.id == post_id).first()

    if post is None:
        raise HTTPException(status_code=404, detail="Post not found")

    # validate expiration
    if timestamp >= post.expires_at.replace(tzinfo=UTC):
        raise HTTPException(status_code=409, detail="Post is expired")

    # add comment
    new_comment = models.PostComment(
        post_id=post_id,
        body=post_comment.body,
        create_user_id=request_user.id,
        created_at=timestamp,
    )

    db.add(new_comment)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    db.refresh(new_comment)
    return new_comment
