from pydantic import BaseModel


class SummaryStatsResponse(BaseModel):
    processed_calls: int
    queued_calls: int
    average_score: float
    manual_review_percent: float


class LeaderboardItem(BaseModel):
    manager_name: str
    average_score: float
    total_calls: int


class WeakSpotItem(BaseModel):
    criterion_name: str
    average_score: float


class TrendPoint(BaseModel):
    period: str
    average_score: float
    calls_count: int
