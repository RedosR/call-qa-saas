from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.application.services.call_service import CallService
from app.infrastructure.db.session import get_db
from app.schemas.tags import AssignTagRequest, CreateTagRequest, TagResponse

router = APIRouter()


@router.post("", response_model=TagResponse, summary="Создать тег")
def create_tag(payload: CreateTagRequest, db: Session = Depends(get_db), _=Depends(get_current_user)):
    tag = CallService(db).create_tag(payload.name, payload.color)
    return TagResponse(id=str(tag.id), name=tag.name, color=tag.color)


@router.post("/{call_id}/assign", summary="Назначить тег звонку")
def assign_tag(call_id: str, payload: AssignTagRequest, db: Session = Depends(get_db), _=Depends(get_current_user)):
    CallService(db).assign_tag(call_id, payload.tag_id)
    return {"message": "Тег назначен"}
