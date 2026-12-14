from datetime import UTC, datetime

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from database import Base


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    topics = Column(JSON, nullable=False)
    create_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    created_at = Column(DateTime, nullable=False)
    expires_at = Column(DateTime, nullable=False)

    creator = relationship("User")
    comments = relationship("PostComment", back_populates="post")
    reactions = relationship("PostReaction")

    @property
    def status(self) -> str:
        timestamp = datetime.now(UTC).replace(tzinfo=None)

        return "Live" if self.expires_at > timestamp else "Expired"


class PostReaction(Base):
    __tablename__ = "post_reactions"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False, index=True)
    value = Column(Integer, nullable=False)  # dislike: -1, like: 1
    react_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    creator = relationship("User")


class PostComment(Base):
    __tablename__ = "post_comments"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False, index=True)
    create_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, nullable=False)

    creator = relationship("User")

    post = relationship("Post", back_populates="comments")
