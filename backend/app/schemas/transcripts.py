from pydantic import BaseModel


class TranscriptSegmentResponse(BaseModel):
    start_sec: float
    end_sec: float
    speaker_role: str
    speaker_label: str
    text: str


class TranscriptResponse(BaseModel):
    call_id: str
    full_text: str
    segments: list[TranscriptSegmentResponse]


class TranscriptSearchResponse(BaseModel):
    call_id: str
    matches: list[TranscriptSegmentResponse]
