from pydantic import BaseModel, Field, conlist


class CriterionScoreLLM(BaseModel):
    criterion_code: str
    criterion_name: str
    score: int = Field(ge=1, le=10)
    reason: str
    evidence: conlist(str, min_length=1)
    recommendation: str
    better_phrase: str
    confidence: float = Field(ge=0, le=1)
    manual_review_required: bool


class AnalysisLLMResult(BaseModel):
    manager_name: str
    overall_score: float = Field(ge=0, le=10)
    sales_readiness_score: float = Field(ge=0, le=10)
    client_interest_level: float = Field(ge=0, le=10)
    churn_risk: float = Field(ge=0, le=1)
    close_probability: float = Field(ge=0, le=1)
    missed_opportunities: list[str]
    bad_phrases: list[str]
    replacement_phrases: list[str]
    key_questions_to_ask: list[str]
    summary: str
    strengths: list[str]
    weaknesses: list[str]
    criteria_scores: conlist(CriterionScoreLLM, min_length=1)


class AnalysisResponse(AnalysisLLMResult):
    analysis_id: str
    call_id: str
    needs_manual_review: bool


class RerunAnalysisRequest(BaseModel):
    force: bool = True


class ManualUpdateScoreItem(BaseModel):
    criterion_code: str
    score: int = Field(ge=1, le=10)
    reason: str
    recommendation: str
    better_phrase: str


class ManualUpdateScoresRequest(BaseModel):
    summary: str
    items: list[ManualUpdateScoreItem]


class CompareVersionsResponse(BaseModel):
    call_id: str
    auto_version: dict
    manual_version: dict | None
