from enum import Enum


class UserRole(str, Enum):
    admin = "admin"
    team_lead = "team_lead"
    qa_analyst = "qa_analyst"


class CallStatus(str, Enum):
    uploaded = "uploaded"
    queued = "queued"
    transcribing = "transcribing"
    analyzing = "analyzing"
    completed = "completed"
    failed = "failed"


class ReviewDecision(str, Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class FeedbackStatus(str, Enum):
    approved = "approved"
    rejected = "rejected"


ROLE_LABELS = {
    UserRole.admin: "Администратор",
    UserRole.team_lead: "Руководитель",
    UserRole.qa_analyst: "Аналитик качества",
}

CALL_STATUS_LABELS = {
    CallStatus.uploaded: "Загружен",
    CallStatus.queued: "В очереди",
    CallStatus.transcribing: "Расшифровка",
    CallStatus.analyzing: "Анализ",
    CallStatus.completed: "Завершён",
    CallStatus.failed: "Ошибка",
}
