from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.application.services.comment_service import CommentService
from app.infrastructure.db.session import get_db
from app.schemas.comments import AddCommentRequest, CommentResponse

router = APIRouter()


@router.post("/{call_id}", response_model=CommentResponse, summary="Добавить комментарий")
def add_comment(call_id: str, payload: AddCommentRequest, db: Session = Depends(get_db), current=Depends(get_current_user)):
    return CommentResponse.model_validate(CommentService(db).add_comment(call_id, current, payload.text))


@router.get("/{call_id}", response_model=list[CommentResponse], summary="Список комментариев")
def list_comments(call_id: str, db: Session = Depends(get_db), _=Depends(get_current_user)):
    return [CommentResponse.model_validate(item) for item in CommentService(db).list_comments(call_id)]
