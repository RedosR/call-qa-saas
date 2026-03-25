from dataclasses import dataclass


@dataclass
class SimilarCaseUsage:
    case_id: str
    reason_ru: str
    similarity_score: float
