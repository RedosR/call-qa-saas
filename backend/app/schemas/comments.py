from datetime import datetime

from pydantic import BaseModel


class AddCommentRequest(BaseModel):
    text: str


class CommentResponse(BaseModel):
    id: str
    text: str
    author_name: str
    created_at: datetime
