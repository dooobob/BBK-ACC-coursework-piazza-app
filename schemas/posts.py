from datetime import datetime
from typing import Literal

from pydantic import AliasPath, BaseModel, ConfigDict, Field, computed_field

TOPICS = Literal["Politics", "Health", "Sport", "Tech"]
REACTIONS = Literal["like", "dislike"]


class CreatePost(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1)
    body: str = Field(min_length=1)
    topics: set[TOPICS] = Field(min_length=1)


class ReactPost(BaseModel):
    value: REACTIONS


class CommentPost(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    body: str = Field(min_length=1)


class CommentPostResponse(BaseModel):
    id: int
    post_id: int
    create_user_id: int
    create_username: str = Field(validation_alias=AliasPath("creator", "username"))
    body: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReactionResponse(BaseModel):
    value: int

    model_config = ConfigDict(from_attributes=True)


class PostResponse(BaseModel):
    id: int
    title: str
    body: str
    topics: list[TOPICS]
    create_user_id: int
    create_username: str = Field(validation_alias=AliasPath("creator", "username"))
    created_at: datetime
    expires_at: datetime
    status: str
    comments: list[CommentPostResponse]

    reactions: list[ReactionResponse] = Field(exclude=True)

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def like(self) -> int:
        return sum(1 for reaction in self.reactions if reaction.value == 1)

    @computed_field
    @property
    def dislike(self) -> int:
        return sum(1 for reaction in self.reactions if reaction.value == -1)


class CreatePostResponse(BaseModel):
    id: int
    title: str
    body: str
    topics: list[TOPICS]
    create_user_id: int
    create_username: str = Field(validation_alias=AliasPath("creator", "username"))
    created_at: datetime
    expires_at: datetime
    status: str

    model_config = ConfigDict(from_attributes=True)


class ReactPostResponse(BaseModel):
    post_id: int
    like: int
    dislike: int
