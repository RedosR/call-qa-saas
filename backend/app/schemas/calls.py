from datetime import datetime

from pydantic import BaseModel


class CallListItem(BaseModel):
    id: str
    date: datetime
    manager: str
    duration: int
    status: str
    status_label: str
    overall_score: float | None
    needs_manual_review: bool
    tags: list[str]


class CallDetailResponse(BaseModel):
    id: str
    manager: str
    filename: str
    date: datetime
    duration: int
    status: str
    status_label: str
    overall_score: float | None
    needs_manual_review: bool
    tags: list[str]
    status_message: str


class UploadCallResponse(BaseModel):
    id: str
    message: str
    status: str
    status_label: str
