from pydantic import BaseModel


class KnowledgeBaseCaseResponse(BaseModel):
    id: str
    title: str
    situation: str
    bad_example: str
    good_example: str
    recommendation: str
    tags: list[str]
    is_active: bool


class ToggleCaseRequest(BaseModel):
    is_active: bool
