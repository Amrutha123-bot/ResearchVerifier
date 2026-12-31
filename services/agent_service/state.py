from typing import TypedDict


class AgentState(TypedDict, total=False):
    claim: str
    limit: int
    document_id: str | None
    evidence: list[dict]
    verdict: str
    explanation: str
    confidence: float | None
    web_search_used: bool
    limited_evidence: bool
    web_search_attempted: bool
    selected_sources: list[str] | None
    academic_search_used: bool
    academic_search_attempted: bool