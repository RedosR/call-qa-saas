from pydantic import BaseModel


class ManagerResponse(BaseModel):
    id: str
    full_name: str
    position: str | None
    team: str | None


class ManagerStatsResponse(BaseModel):
    manager_id: str
    manager_name: str
    total_calls: int
    average_score: float
    weak_criteria: list[str]
