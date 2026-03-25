from sqlalchemy import select
from sqlalchemy.orm import Session

from app.application.services.analysis_service import AnalysisService
from app.application.services.providers_factory import ProvidersFactory
from app.models.entities import CallRecord, CallTranscript, TranscriptSegment
from app.models.enums import CALL_STATUS_LABELS, CallStatus


class CallProcessingService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.stt = ProvidersFactory.speech_to_text()
        self.diarization = ProvidersFactory.diarization()

    def run_transcription(self, call_id: str) -> None:
        call = self.db.get(CallRecord, call_id)
        if not call:
            return
        call.status = CallStatus.transcribing
        call.status_message_ru = "Выполняется расшифровка звонка"
        self.db.commit()

        segments = self.stt.transcribe(call.storage_path)
        segments = self.diarization.diarize(segments)
        transcript = self.db.execute(select(CallTranscript).where(CallTranscript.call_id == call.id)).scalar_one_or_none()
        if not transcript:
            transcript = CallTranscript(call_id=call.id, full_text="")
            self.db.add(transcript)
            self.db.flush()

        transcript.full_text = "\n".join([s["text"] for s in segments])
        self.db.query(TranscriptSegment).filter(TranscriptSegment.transcript_id == transcript.id).delete()
        for item in segments:
            self.db.add(
                TranscriptSegment(
                    transcript_id=transcript.id,
                    start_sec=item["start_sec"],
                    end_sec=item["end_sec"],
                    speaker_role=item["speaker_role"],
                    text=item["text"],
                )
            )
        call.status = CallStatus.analyzing
        call.status_message_ru = CALL_STATUS_LABELS[CallStatus.analyzing]
        self.db.commit()

    def run_analysis(self, call_id: str) -> None:
        analysis_service = AnalysisService(self.db)
        analysis_service.analyze_call(call_id)
