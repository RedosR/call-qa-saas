from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import CriterionWeight, EvaluationCriterion
from app.schemas.criteria import ChangeWeightsRequest, CreateCriterionRequest, ReorderCriteriaRequest, UpdateCriterionRequest


class CriteriaService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_criteria(self) -> list[dict]:
        criteria = self.db.execute(select(EvaluationCriterion).order_by(EvaluationCriterion.order_index)).scalars().all()
        result = []
        for c in criteria:
            weight = self.db.execute(select(CriterionWeight.weight).where(CriterionWeight.criterion_id == c.id)).scalars().first() or 1.0
            result.append(
                {
                    "id": str(c.id),
                    "code": c.code,
                    "name": c.name,
                    "description": c.description,
                    "weight": float(weight),
                    "is_active": c.is_active,
                    "order_index": c.order_index,
                }
            )
        return result

    def create_criterion(self, payload: CreateCriterionRequest) -> dict:
        criterion = EvaluationCriterion(
            code=payload.code,
            name=payload.name,
            description=payload.description,
            order_index=payload.order_index,
        )
        self.db.add(criterion)
        self.db.flush()
        self.db.add(CriterionWeight(criterion_id=criterion.id, weight=payload.weight))
        self.db.commit()
        return {"message": "Критерий создан"}

    def update_criterion(self, criterion_id: str, payload: UpdateCriterionRequest) -> dict:
        criterion = self.db.get(EvaluationCriterion, criterion_id)
        if not criterion:
            raise ValueError("Критерий не найден")
        updates = payload.model_dump(exclude_none=True)
        for key, value in updates.items():
            setattr(criterion, key, value)
        self.db.commit()
        return {"message": "Критерий обновлён"}

    def reorder(self, payload: ReorderCriteriaRequest) -> dict:
        criteria = self.db.execute(select(EvaluationCriterion)).scalars().all()
        by_code = {c.code: c for c in criteria}
        for idx, code in enumerate(payload.ordered_codes):
            if code in by_code:
                by_code[code].order_index = idx
        self.db.commit()
        return {"message": "Порядок критериев обновлён"}

    def change_weights(self, payload: ChangeWeightsRequest) -> dict:
        criteria = self.db.execute(select(EvaluationCriterion)).scalars().all()
        by_code = {c.code: c for c in criteria}
        for code, weight in payload.weights.items():
            criterion = by_code.get(code)
            if not criterion:
                continue
            entity = self.db.execute(
                select(CriterionWeight).where(CriterionWeight.criterion_id == criterion.id)
            ).scalar_one_or_none()
            if not entity:
                entity = CriterionWeight(criterion_id=criterion.id, weight=weight)
                self.db.add(entity)
            else:
                entity.weight = weight
        self.db.commit()
        return {"message": "Веса критериев обновлены"}
