from pydantic import BaseModel, Field


class CriterionResponse(BaseModel):
    id: str
    code: str
    name: str
    description: str
    weight: float
    is_active: bool
    order_index: int


class CreateCriterionRequest(BaseModel):
    code: str
    name: str
    description: str
    weight: float = Field(gt=0, le=10)
    order_index: int = 0


class UpdateCriterionRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None


class ReorderCriteriaRequest(BaseModel):
    ordered_codes: list[str]


class ChangeWeightsRequest(BaseModel):
    weights: dict[str, float]
