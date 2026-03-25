from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.application.services.call_service import CallService
from app.infrastructure.db.session import get_db
from app.models.enums import CALL_STATUS_LABELS
from app.schemas.calls import CallDetailResponse, CallListItem, UploadCallResponse

router = APIRouter()


@router.post("/upload", response_model=UploadCallResponse, summary="Загрузка звонка")
async def upload_call(
    manager_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current=Depends(get_current_user),
):
    service = CallService(db)
    content = await file.read()
    try:
        call = service.upload_call(
            uploaded_by=current,
            manager_id=manager_id,
            filename=file.filename or "call.wav",
            mime_type=file.content_type or "audio/wav",
            content=content,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return UploadCallResponse(
        id=str(call.id),
        message="Звонок загружен и поставлен в очередь обработки.",
        status=call.status.value,
        status_label=CALL_STATUS_LABELS[call.status],
    )


@router.get("", response_model=list[CallListItem], summary="Список звонков")
def list_calls(db: Session = Depends(get_db), _=Depends(get_current_user)):
    service = CallService(db)
    rows = service.list_calls()
    result = []
    for call in rows:
        result.append(
            CallListItem(
                id=str(call.id),
                date=call.call_datetime,
                manager=call.manager.full_name if call.manager else "Не указан",
                duration=call.duration_sec,
                status=call.status.value,
                status_label=CALL_STATUS_LABELS[call.status],
                overall_score=float(call.overall_score) if call.overall_score is not None else None,
                needs_manual_review=call.needs_manual_review,
                tags=[t.tag.name for t in call.tags],
            )
        )
    return result


@router.get("/{call_id}", response_model=CallDetailResponse, summary="Детали звонка")
def get_call(call_id: str, db: Session = Depends(get_db), _=Depends(get_current_user)):
    service = CallService(db)
    call = service.get_call(call_id)
    if not call:
        raise HTTPException(status_code=404, detail="Звонок не найден")
    return CallDetailResponse(
        id=str(call.id),
        manager=call.manager.full_name if call.manager else "Не указан",
        filename=call.filename,
        date=call.call_datetime,
        duration=call.duration_sec,
        status=call.status.value,
        status_label=CALL_STATUS_LABELS[call.status],
        overall_score=float(call.overall_score) if call.overall_score is not None else None,
        needs_manual_review=call.needs_manual_review,
        tags=[t.tag.name for t in call.tags],
        status_message=call.status_message_ru,
    )


@router.delete("/{call_id}", summary="Удалить звонок")
def delete_call(call_id: str, db: Session = Depends(get_db), _=Depends(get_current_user)):
    service = CallService(db)
    if not service.delete_call(call_id):
        raise HTTPException(status_code=404, detail="Звонок не найден")
    return {"message": "Звонок удалён"}


@router.post("/{call_id}/retry", summary="Повторная обработка звонка")
def retry_processing(call_id: str, db: Session = Depends(get_db), _=Depends(get_current_user)):
    service = CallService(db)
    call = service.retry_processing(call_id)
    if not call:
        raise HTTPException(status_code=404, detail="Звонок не найден")
    return {"message": "Повторная обработка поставлена в очередь", "status": call.status.value}
