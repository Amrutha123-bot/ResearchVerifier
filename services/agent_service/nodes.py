import logging
from services.agent_service.evidence_quality import prepare_evidence
from services.agent_service.state import AgentState
from services.agent_service.retrieval import retrieve_evidence
from services.agent_service.verification import verify_with_evidence
from services.agent_service.web_search import web_search
from services.agent_service.academic_search import academic_search

logger = logging.getLogger(__name__)


def retrieve_node(state: AgentState) -> dict:
    document_evidence = retrieve_evidence(
        query=state["claim"],
        limit=state.get("limit", 5),
        document_id=state.get("document_id"),
    )
    relevant_document_evidence = [
        item
        for item in document_evidence
        if item.get("rerank_score", float("-inf")) >= 0.0
    ]
    return {
        "evidence": state.get("evidence", []) + relevant_document_evidence
    }

def academic_search_node(state: AgentState) -> dict:
    try:
        academic_evidence = academic_search(
            query=state["claim"],
            limit=state.get("limit", 5),
        )

        return {
            "evidence": state.get("evidence", []) + academic_evidence,
            "academic_search_attempted": True,
            "academic_search_used": bool(academic_evidence),
            "limited_evidence": (
                state.get("limited_evidence", False)
                or not bool(academic_evidence)
            ),
        }

    except Exception as exc:
        logger.warning(
            "Academic search failed: %s",
            type(exc).__name__,
        )

        return {
            "evidence": state.get("evidence", []),
            "academic_search_attempted": True,
            "academic_search_used": False,
            "limited_evidence": True,
        }

def verify_node(state: AgentState) -> dict:
    prepared_evidence = prepare_evidence(
        state.get("evidence", [])
    )

    result = verify_with_evidence(
        claim=state["claim"],
        evidence=prepared_evidence,
    )

    explanation = result["explanation"]

    if state.get("web_search_attempted") and not state.get(
        "web_search_used", False
    ):
        explanation += (
            " Web evidence was unavailable or returned no usable results."
        )

    if state.get("academic_search_attempted") and not state.get(
        "academic_search_used", False
    ):
        explanation += (
            " Academic evidence was unavailable or returned no usable results."
        )

    if state.get("limited_evidence", False):
        explanation += (
            " This verdict is based only on the evidence that was available."
        )

    return {
        "verdict": result["verdict"],
        "explanation": explanation,
        "confidence": result["confidence"],
        "limited_evidence": state.get("limited_evidence", False),
        "evidence": prepared_evidence,
    }


def web_search_node(state: AgentState) -> dict:
    try:
        web_evidence = web_search(
            query=state["claim"],
            limit=state.get("limit", 5),
        )

        return {
            "evidence": state.get("evidence", []) + web_evidence,
            "web_search_attempted": True,
            "web_search_used": bool(web_evidence),
            "limited_evidence": (
                state.get("limited_evidence", False)
                or not bool(web_evidence)
            ),
        }

    except Exception as exc:
        logger.warning(
            "Web search failed: %s",
            type(exc).__name__,
        )

        return {
            "evidence": state.get("evidence", []),
            "web_search_attempted": True,
            "web_search_used": False,
            "limited_evidence": True,
        }