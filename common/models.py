import enum
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Float,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Boolean,
    BigInteger
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship

from common.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class InputType(str, enum.Enum):
    text = "text"
    pdf = "pdf"


class SubmissionStatus(str, enum.Enum):
    queued = "queued"
    extracting = "extracting"
    review_required = "review_required"
    verifying = "verifying"
    completed = "completed"
    partial = "partial"
    failed = "failed"


class ClaimStatus(str, enum.Enum):
    draft = "draft"
    approved = "approved"
    queued = "queued"
    running = "running"
    done = "done"
    failed = "failed"
    excluded = "excluded"


class VerdictLabel(str, enum.Enum):
    supported = "supported"
    refuted = "refuted"
    not_enough_info = "not_enough_info"


class EvidenceClassification(str, enum.Enum):
    supports = "supports"
    refutes = "refutes"
    neutral = "neutral"
    unclassified = "unclassified"


class SourceType(str, enum.Enum):
    document = "document"
    web = "web"
    academic = "academic"


class ContentType(str, enum.Enum):
    full_text = "full_text"
    abstract = "abstract"
    metadata_only = "metadata_only"


class PendingActionStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    input_type = Column(Enum(InputType), nullable=False)
    input_text = Column(Text, nullable=True)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=True, index=True)
    status = Column(Enum(SubmissionStatus), nullable=False, default=SubmissionStatus.queued)
    selected_sources = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    claims = relationship("Claim", back_populates="submission", cascade="all, delete-orphan")
    document = relationship("Document", back_populates="submissions")


class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = Column(String(255), nullable=False)
    mime_type = Column(String(100), nullable=False)
    pages = Column(Integer, nullable=True)
    status = Column(String(50), nullable=False, default="uploaded")

    # Distributed worker ownership and lease tracking.
    processing_owner = Column(String(36), nullable=True)
    processing_started_at = Column(DateTime(timezone=True), nullable=True)
    processing_lease_expires_at = Column(DateTime(timezone=True), nullable=True)
    processing_attempts = Column(Integer, nullable=False, default=0, server_default="0")

    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)

    chunks = relationship("Chunk", back_populates="document", cascade="all, delete-orphan")
    submissions = relationship("Submission", back_populates="document")

class Chunk(Base):
    __tablename__ = "chunks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False, index=True)
    page = Column(Integer, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)
    embedding_id = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)

    document = relationship("Document", back_populates="chunks")

    __table_args__ = (
        UniqueConstraint("document_id", "page", "chunk_index", name="uq_document_page_chunk"),
        Index("ix_chunk_document_page", "document_id", "page"),
    )


class Claim(Base):
    __tablename__ = "claims"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    submission_id = Column(UUID(as_uuid=True), ForeignKey("submissions.id"), nullable=False, index=True)
    text = Column(Text, nullable=False)
    status = Column(Enum(ClaimStatus), nullable=False, default=ClaimStatus.draft)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)

    submission = relationship("Submission", back_populates="claims")
    verdicts = relationship("Verdict", back_populates="claim", cascade="all, delete-orphan")


class Verdict(Base):
    __tablename__ = "verdicts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    claim_id = Column(UUID(as_uuid=True), ForeignKey("claims.id"), nullable=False, index=True)
    label = Column(Enum(VerdictLabel), nullable=False)
    explanation = Column(Text, nullable=False)
    confidence = Column(Float, nullable=True)
    contradiction_flag = Column(Boolean, nullable=False, default=False)
    contradiction_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)

    claim = relationship("Claim", back_populates="verdicts")
    evidence = relationship("Evidence", back_populates="verdict", cascade="all, delete-orphan")
    eval_scores = relationship("EvalScore", back_populates="verdict", cascade="all, delete-orphan")
    feedback = relationship("Feedback", back_populates="verdict", cascade="all, delete-orphan")


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    verdict_id = Column(UUID(as_uuid=True), ForeignKey("verdicts.id"), nullable=False, index=True)
    source_type = Column(Enum(SourceType), nullable=False)
    content_type = Column(Enum(ContentType), nullable=False)
    classification = Column(Enum(EvidenceClassification), nullable=False)
    title = Column(String(500), nullable=True)
    source_url = Column(String(1000), nullable=True)
    source_ref = Column(String(500), nullable=True)
    snippet = Column(Text, nullable=False)
    publication_date = Column(DateTime(timezone=True), nullable=True)
    citation_count = Column(Integer, nullable=True)
    relevance_score = Column(Float, nullable=True)
    retrieved_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)

    verdict = relationship("Verdict", back_populates="evidence")


class EvalScore(Base):
    __tablename__ = "eval_scores"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    verdict_id = Column(UUID(as_uuid=True), ForeignKey("verdicts.id"), nullable=False)
    faithfulness = Column(Float, nullable=True)
    context_precision = Column(Float, nullable=True)
    judge_model = Column(String(100), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)

    verdict = relationship("Verdict", back_populates="eval_scores")
    __table_args__ = (
        UniqueConstraint("verdict_id", name="uq_eval_scores_verdict_id"),
    )


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    verdict_id = Column(UUID(as_uuid=True), ForeignKey("verdicts.id"), nullable=False, index=True)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)

    verdict = relationship("Verdict", back_populates="feedback")


class PendingAction(Base):
    __tablename__ = "pending_actions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tool_name = Column(String(100), nullable=False)
    payload = Column(JSONB, nullable=False)
    status = Column(Enum(PendingActionStatus), nullable=False, default=PendingActionStatus.pending)
    requested_by = Column(String(100), nullable=False)
    decided_by = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)
    decided_at = Column(DateTime(timezone=True), nullable=True)
    execution_status = Column(
        String(20),
        nullable=False,
        default="not_started",
        server_default="not_started",
    )
    executed_at = Column(DateTime(timezone=True), nullable=True)
    execution_error = Column(Text, nullable=True)
class OutboxEvent(Base):
    """Durable event waiting to be delivered to RabbitMQ."""

    __tablename__ = "outbox_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_type = Column(String(100), nullable=False)
    aggregate_type = Column(
        String(20),
        nullable=False,
        default="document",
        server_default="document",
    )
    aggregate_id = Column(
        UUID(as_uuid=True),
        nullable=False,
        index=True,
    )
    payload = Column(JSONB, nullable=False)
    status = Column(String(20), nullable=False, default="pending", server_default="pending")
    attempts = Column(Integer, nullable=False, default=0, server_default="0")
    locked_by = Column(String(36), nullable=True)
    locked_until = Column(DateTime(timezone=True), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True)
    last_error = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)

    __table_args__ = (
        Index("ix_outbox_status_created", "status", "created_at"),
    )

class KafkaOutboxEvent(Base):
    """Durable events waiting to be delivered to Kafka."""

    __tablename__ = "kafka_outbox_events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topic = Column(String(120), nullable=False)
    event_key = Column(String(200), nullable=False)
    event_type = Column(String(100), nullable=False)
    aggregate_type = Column(String(30), nullable=False)
    aggregate_id = Column(UUID(as_uuid=True), nullable=False)
    payload = Column(JSONB, nullable=False)
    status = Column(
        String(20), nullable=False, default="pending", server_default="pending"
    )
    attempts = Column(Integer, nullable=False, default=0, server_default="0")
    locked_by = Column(String(36), nullable=True)
    locked_until = Column(DateTime(timezone=True), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True)
    last_error = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)

    __table_args__ = (
        Index("ix_kafka_outbox_status_created", "status", "created_at"),
    )

class KafkaProcessedEvent(Base):
    """Tracks Kafka events successfully processed by this service."""

    __tablename__ = "kafka_processed_events"

    event_id = Column(UUID(as_uuid=True), primary_key=True)
    topic = Column(String(120), nullable=False)
    partition = Column(Integer, nullable=False)
    offset = Column(BigInteger, nullable=False)
    processed_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=utc_now,
    )