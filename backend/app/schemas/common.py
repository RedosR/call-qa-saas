from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MessageResponse(BaseModel):
    message: str


class PaginationResponse(BaseModel):
    total: int
    page: int
    page_size: int


class AuditInfo(BaseModel):
    created_at: datetime
    updated_at: datetime | None = None
    id: UUID
