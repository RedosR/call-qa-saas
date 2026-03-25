from pydantic import BaseModel


class CreateTagRequest(BaseModel):
    name: str
    color: str = "#64748b"


class AssignTagRequest(BaseModel):
    tag_id: str


class TagResponse(BaseModel):
    id: str
    name: str
    color: str
