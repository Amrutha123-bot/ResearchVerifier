from datetime import datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from common.models import InputType, SourceType, Claim, ClaimStatus


class SubmissionCreate(BaseModel):
    input_type: InputType
    input_text: Optional[str] = None
    document_id: Optional[UUID] = None
    selected_sources: Optional[List[SourceType]] = None

    @field_validator("input_text", mode="after")
    @classmethod
    def strip_text(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            return v.strip()
        return v

    @model_validator(mode="after")
    def validate_inputs(self) -> "SubmissionCreate":
        if self.input_type == InputType.text:
            if not self.input_text:
                raise ValueError("input_text is required for text submissions")
            if len(self.input_text) > 10000:
                raise ValueError("input_text exceeds 10000 character limit")
            if self.document_id:
                raise ValueError("document_id must not be provided for text submissions")
        elif self.input_type == InputType.pdf:
            if not self.document_id:
                raise ValueError("document_id is required for PDF submissions")
            if self.input_text:
                raise ValueError("input_text must not be provided for PDF submissions")
        return self


class SubmissionRead(BaseModel):
    id: UUID
    input_type: str
    input_text: Optional[str] = None
    document_id: Optional[UUID] = None
    status: str
    selected_sources: Optional[List[str]] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ClaimRead(BaseModel):
    id: UUID
    submission_id: UUID
    text: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ClaimEdit(BaseModel):
    text: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(draft|excluded)$")

    @field_validator("text", mode="after")
    @classmethod
    def strip_text(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            return v.strip()
        return v

    @model_validator(mode="after")
    def validate_not_empty(self) -> "ClaimEdit":
        if self.text is None and self.status is None:
            raise ValueError("At least one of text or status must be provided")
        if self.text == "":
            raise ValueError("text must not be blank")
        if self.text is not None and len(self.text) > 10000:
            raise ValueError("text exceeds 10000 character limit")
        return self


class ClaimVerify(BaseModel):
    claim_ids: List[UUID] = Field(min_length=1, max_length=5)

    @model_validator(mode="after")
    def validate_unique(self) -> "ClaimVerify":
        if len(set(self.claim_ids)) != len(self.claim_ids):
            raise ValueError("claim_ids must be unique")
        return self


class ClaimVerifyResponse(BaseModel):
    message: str
    approved_claims: List[UUID] = Field(default_factory=list)


class VerdictRead(BaseModel):
    id: UUID
    claim_id: UUID
    label: str
    explanation: str
    confidence: Optional[float] = None
    contradiction_flag: bool
    contradiction_reason: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EvidenceRead(BaseModel):
    id: UUID
    verdict_id: UUID
    source_type: str
    content_type: str
    classification: str
    title: Optional[str] = None
    source_url: Optional[str] = None
    source_ref: Optional[str] = None
    snippet: str
    publication_date: Optional[datetime] = None
    citation_count: Optional[int] = None
    relevance_score: Optional[float] = None
    retrieved_at: datetime

    model_config = ConfigDict(from_attributes=True)

class FeedbackCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: Optional[str] = None

    @field_validator("comment", mode="after")
    @classmethod
    def strip_comment(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            v = v.strip()
            return v or None
        return v


class FeedbackRead(BaseModel):
    id: UUID
    verdict_id: UUID
    rating: int
    comment: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ClaimDetailRead(ClaimRead):
    verdict: Optional[VerdictRead] = None
    evidence: List[EvidenceRead] = Field(default_factory=list)


class SubmissionDetailRead(SubmissionRead):
    claims: List[ClaimRead] = Field(default_factory=list)


class ClaimCreate(BaseModel):
    """Request schema for manual claim entry via POST /submissions/{submission_id}/claims."""
    texts: List[str] = Field(min_length=1, max_length=5, description="List of claim texts to create. Maximum 5 total claims per submission including existing.")

    @field_validator("texts")
    @classmethod
    def reject_empty_strings_and_validate_length(cls, v: List[str]) -> List[str]:
        result: List[str] = []
        for text in v:
            if not text or not text.strip():
                raise ValueError("Claim texts must not be empty or blank")
            if len(text) > 10000:
                raise ValueError("Claim text exceeds 10000 character limit")
            result.append(text.strip())
        return result


class ClaimCreatedResponse(BaseModel):
    """Response schema for claim creation, returns created claims with UUIDs."""
    submission_id: UUID
    status: str
    claims: List[ClaimRead]
    total_claims: int