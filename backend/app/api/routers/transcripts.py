from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps.auth import get_current_user
from app.infrastructure.db.session import get_db
from app.models.entities import CallTranscript, TranscriptSegment
from app.schemas.transcripts import TranscriptResponse, TranscriptSearchResponse, TranscriptSegmentResponse

router = APIRouter()


@router.get("/{call_id}", response_model=TranscriptResponse, summary="Получить расшифровку")
def get_transcript(call_id: str, db: Session = Depends(get_db), _=Depends(get_current_user)):
    transcript = db.execute(select(CallTranscript).where(CallTranscript.call_id == call_id)).scalar_one_or_none()
    if not transcript:
        raise HTTPException(status_code=404, detail="Расшифровка не найдена")
    segments = db.execute(
        select(TranscriptSegment).where(TranscriptSegment.transcript_id == transcript.id).order_by(TranscriptSegment.start_sec)
    ).scalars().all()
    return TranscriptResponse(
        call_id=call_id,
        full_text=transcript.full_text,
        segments=[
            TranscriptSegmentResponse(
                start_sec=s.start_sec,
                end_sec=s.end_sec,
                speaker_role=s.speaker_role,
                speaker_label="Менеджер" if s.speaker_role == "manager" else "Клиент",
                text=s.text,
            )
            for s in segments
        ],
    )


@router.get("/{call_id}/search", response_model=TranscriptSearchResponse, summary="Поиск по расшифровке")
def search_in_transcript(
    call_id: str,
    q: str = Query(..., min_length=2),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    transcript = db.execute(select(CallTranscript).where(CallTranscript.call_id == call_id)).scalar_one_or_none()
    if not transcript:
        raise HTTPException(status_code=404, detail="Расшифровка не найдена")
    segments = db.execute(
        select(TranscriptSegment)
        .where(TranscriptSegment.transcript_id == transcript.id, TranscriptSegment.text.ilike(f"%{q}%"))
        .order_by(TranscriptSegment.start_sec)
    ).scalars().all()
    return TranscriptSearchResponse(
        call_id=call_id,
        matches=[
            TranscriptSegmentResponse(
                start_sec=s.start_sec,
                end_sec=s.end_sec,
                speaker_role=s.speaker_role,
                speaker_label="Менеджер" if s.speaker_role == "manager" else "Клиент",
                text=s.text,
            )
            for s in segments
        ],
    )
