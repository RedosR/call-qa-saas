from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.db.base import Base
from app.models.enums import CallStatus, FeedbackStatus, ReviewDecision, UserRole


def _uuid():
    return uuid4()


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class Team(Base, TimestampMixin):
    __tablename__ = "teams"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text())
    users: Mapped[list["User"]] = relationship(back_populates="team")
    managers: Mapped[list["ManagerProfile"]] = relationship(back_populates="team")


class Role(Base):
    __tablename__ = "roles"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    code: Mapped[UserRole] = mapped_column(Enum(UserRole, name="user_role"), unique=True, nullable=False)
    label_ru: Mapped[str] = mapped_column(String(100), nullable=False)
    users: Mapped[list["User"]] = relationship(back_populates="role")


class User(Base, TimestampMixin):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    role_id: Mapped[str] = mapped_column(ForeignKey("roles.id"), nullable=False)
    team_id: Mapped[str | None] = mapped_column(ForeignKey("teams.id"))
    role: Mapped["Role"] = relationship(back_populates="users")
    team: Mapped["Team | None"] = relationship(back_populates="users")
    comments: Mapped[list["Comment"]] = relationship(back_populates="author")


class ManagerProfile(Base, TimestampMixin):
    __tablename__ = "manager_profiles"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255))
    position: Mapped[str | None] = mapped_column(String(120))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    team_id: Mapped[str | None] = mapped_column(ForeignKey("teams.id"))
    team: Mapped["Team | None"] = relationship(back_populates="managers")
    calls: Mapped[list["CallRecord"]] = relationship(back_populates="manager")


class Tag(Base, TimestampMixin):
    __tablename__ = "tags"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    name: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    color: Mapped[str] = mapped_column(String(20), default="#64748b", nullable=False)
    calls: Mapped[list["CallTag"]] = relationship(back_populates="tag")


class CallRecord(Base, TimestampMixin):
    __tablename__ = "call_records"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    manager_id: Mapped[str] = mapped_column(ForeignKey("manager_profiles.id"), nullable=False)
    uploaded_by_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_path: Mapped[str] = mapped_column(String(512), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    duration_sec: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[CallStatus] = mapped_column(Enum(CallStatus, name="call_status"), default=CallStatus.uploaded)
    status_message_ru: Mapped[str] = mapped_column(String(255), default="Файл загружен", nullable=False)
    call_datetime: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    overall_score: Mapped[float | None] = mapped_column(Numeric(4, 2))
    needs_manual_review: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    manager: Mapped["ManagerProfile"] = relationship(back_populates="calls")
    transcript: Mapped["CallTranscript | None"] = relationship(back_populates="call", uselist=False)
    analyses: Mapped[list["CallAnalysis"]] = relationship(back_populates="call")
    versions: Mapped[list["AnalysisVersion"]] = relationship(back_populates="call")
    tags: Mapped[list["CallTag"]] = relationship(back_populates="call")
    comments: Mapped[list["Comment"]] = relationship(back_populates="call")


class CallTag(Base):
    __tablename__ = "call_tags"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    call_id: Mapped[str] = mapped_column(ForeignKey("call_records.id"), nullable=False)
    tag_id: Mapped[str] = mapped_column(ForeignKey("tags.id"), nullable=False)
    call: Mapped["CallRecord"] = relationship(back_populates="tags")
    tag: Mapped["Tag"] = relationship(back_populates="calls")


class CallTranscript(Base, TimestampMixin):
    __tablename__ = "call_transcripts"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    call_id: Mapped[str] = mapped_column(ForeignKey("call_records.id"), unique=True, nullable=False)
    full_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    language: Mapped[str] = mapped_column(String(12), default="ru", nullable=False)
    call: Mapped["CallRecord"] = relationship(back_populates="transcript")
    segments: Mapped[list["TranscriptSegment"]] = relationship(back_populates="transcript")


class TranscriptSegment(Base):
    __tablename__ = "transcript_segments"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    transcript_id: Mapped[str] = mapped_column(ForeignKey("call_transcripts.id"), nullable=False)
    start_sec: Mapped[float] = mapped_column(Float, nullable=False)
    end_sec: Mapped[float] = mapped_column(Float, nullable=False)
    speaker_role: Mapped[str] = mapped_column(String(20), nullable=False)  # manager | client
    text: Mapped[str] = mapped_column(Text, nullable=False)
    transcript: Mapped["CallTranscript"] = relationship(back_populates="segments")


class EvaluationCriterion(Base, TimestampMixin):
    __tablename__ = "evaluation_criteria"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    code: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    weights: Mapped[list["CriterionWeight"]] = relationship(back_populates="criterion")


class CriterionWeight(Base, TimestampMixin):
    __tablename__ = "criterion_weights"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    criterion_id: Mapped[str] = mapped_column(ForeignKey("evaluation_criteria.id"), nullable=False)
    team_id: Mapped[str | None] = mapped_column(ForeignKey("teams.id"))
    weight: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    criterion: Mapped["EvaluationCriterion"] = relationship(back_populates="weights")


class CallAnalysis(Base, TimestampMixin):
    __tablename__ = "call_analyses"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    call_id: Mapped[str] = mapped_column(ForeignKey("call_records.id"), nullable=False)
    analysis_version_id: Mapped[str | None] = mapped_column(ForeignKey("analysis_versions.id"))
    manager_name: Mapped[str] = mapped_column(String(255), nullable=False)
    overall_score: Mapped[float] = mapped_column(Float, nullable=False)
    sales_readiness_score: Mapped[float] = mapped_column(Float, nullable=False)
    client_interest_level: Mapped[float] = mapped_column(Float, nullable=False)
    churn_risk: Mapped[float] = mapped_column(Float, nullable=False)
    close_probability: Mapped[float] = mapped_column(Float, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    strengths: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    weaknesses: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    missed_opportunities: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    bad_phrases: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    replacement_phrases: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    key_questions_to_ask: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    needs_manual_review: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    llm_trace: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    call: Mapped["CallRecord"] = relationship(back_populates="analyses")
    scores: Mapped[list["AnalysisCriterionScore"]] = relationship(back_populates="analysis")
    recommendations: Mapped[list["AnalysisRecommendation"]] = relationship(back_populates="analysis")
    manual_reviews: Mapped[list["ManualReview"]] = relationship(back_populates="analysis")
    similar_cases: Mapped[list["SimilarCaseLink"]] = relationship(back_populates="analysis")


class AnalysisCriterionScore(Base, TimestampMixin):
    __tablename__ = "analysis_criterion_scores"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    analysis_id: Mapped[str] = mapped_column(ForeignKey("call_analyses.id"), nullable=False)
    criterion_id: Mapped[str] = mapped_column(ForeignKey("evaluation_criteria.id"), nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    short_reason: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_snippets: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    strengths: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    weaknesses: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    recommendation: Mapped[str] = mapped_column(Text, nullable=False)
    suggested_better_phrase: Mapped[str] = mapped_column(Text, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    needs_manual_review: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    analysis: Mapped["CallAnalysis"] = relationship(back_populates="scores")


class AnalysisRecommendation(Base, TimestampMixin):
    __tablename__ = "analysis_recommendations"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    analysis_id: Mapped[str] = mapped_column(ForeignKey("call_analyses.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    details: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(20), default="medium", nullable=False)
    analysis: Mapped["CallAnalysis"] = relationship(back_populates="recommendations")


class AnalysisVersion(Base, TimestampMixin):
    __tablename__ = "analysis_versions"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    call_id: Mapped[str] = mapped_column(ForeignKey("call_records.id"), nullable=False)
    version_number: Mapped[int] = mapped_column(Integer, nullable=False)
    source: Mapped[str] = mapped_column(String(20), nullable=False)  # auto | manual
    prompt_template_ru: Mapped[str | None] = mapped_column(Text)
    response_json: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    provenance: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    call: Mapped["CallRecord"] = relationship(back_populates="versions")


class ManualReview(Base, TimestampMixin):
    __tablename__ = "manual_reviews"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    analysis_id: Mapped[str] = mapped_column(ForeignKey("call_analyses.id"), nullable=False)
    reviewer_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    corrected_scores: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    decision: Mapped[ReviewDecision] = mapped_column(Enum(ReviewDecision, name="review_decision"), default=ReviewDecision.pending)
    analysis: Mapped["CallAnalysis"] = relationship(back_populates="manual_reviews")


class VerifiedFeedback(Base, TimestampMixin):
    __tablename__ = "verified_feedback"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    manual_review_id: Mapped[str] = mapped_column(ForeignKey("manual_reviews.id"), nullable=False)
    analysis_id: Mapped[str] = mapped_column(ForeignKey("call_analyses.id"), nullable=False)
    status: Mapped[FeedbackStatus] = mapped_column(Enum(FeedbackStatus, name="feedback_status"), nullable=False)
    feedback_text: Mapped[str] = mapped_column(Text, nullable=False)
    better_phrase: Mapped[str | None] = mapped_column(Text)
    is_converted_to_case: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class KnowledgeBaseCase(Base, TimestampMixin):
    __tablename__ = "knowledge_base_cases"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    situation: Mapped[str] = mapped_column(Text, nullable=False)
    bad_example: Mapped[str] = mapped_column(Text, nullable=False)
    good_example: Mapped[str] = mapped_column(Text, nullable=False)
    recommendation: Mapped[str] = mapped_column(Text, nullable=False)
    tags: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    embedding: Mapped[list] = mapped_column(JSONB, default=list, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    source_feedback_id: Mapped[str | None] = mapped_column(ForeignKey("verified_feedback.id"))
    similar_links: Mapped[list["SimilarCaseLink"]] = relationship(back_populates="knowledge_case")


class SimilarCaseLink(Base, TimestampMixin):
    __tablename__ = "similar_case_links"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    analysis_id: Mapped[str] = mapped_column(ForeignKey("call_analyses.id"), nullable=False)
    knowledge_case_id: Mapped[str] = mapped_column(ForeignKey("knowledge_base_cases.id"), nullable=False)
    similarity_score: Mapped[float] = mapped_column(Float, nullable=False)
    reason_ru: Mapped[str] = mapped_column(Text, nullable=False)
    analysis: Mapped["CallAnalysis"] = relationship(back_populates="similar_cases")
    knowledge_case: Mapped["KnowledgeBaseCase"] = relationship(back_populates="similar_links")


class Comment(Base, TimestampMixin):
    __tablename__ = "comments"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    call_id: Mapped[str] = mapped_column(ForeignKey("call_records.id"), nullable=False)
    author_id: Mapped[str] = mapped_column(ForeignKey("users.id"), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    call: Mapped["CallRecord"] = relationship(back_populates="comments")
    author: Mapped["User"] = relationship(back_populates="comments")


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[str] = mapped_column(UUID(as_uuid=True), primary_key=True, default=_uuid)
    actor_user_id: Mapped[str | None] = mapped_column(ForeignKey("users.id"))
    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(80), nullable=False)
    action: Mapped[str] = mapped_column(String(80), nullable=False)
    details: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
