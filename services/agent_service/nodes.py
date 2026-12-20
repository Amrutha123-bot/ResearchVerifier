import logging

from services.agent_service.state import AgentState
from services.agent_service.retrieval import retrieve_evidence
from services.agent_service.verification import verify_with_evidence
from services.agent_service.web_search import web_search

logger = logging.getLogger(__name__)


def retrieve_node(state: AgentState) -> dict:
    evidence = retrieve_evidence(
        query=state["claim"],
        limit=state.get("limit", 5),
        document_id=state.get("document_id"),
    )

    return {"evidence": evidence}


def verify_node(state: AgentState) -> dict:
    result = verify_with_evidence(
        claim=state["claim"],
        evidence=state.get("evidence", []),
    )

    explanation = result["explanation"]
    limited_evidence = state.get("limited_evidence", False)

    if limited_evidence:
        explanation += (
            " Web evidence was unavailable or returned no usable results. "
            "This verdict is based only on the available document evidence."
        )

    return {
        "verdict": result["verdict"],
        "explanation": explanation,
        "confidence": result["confidence"],
        "limited_evidence": limited_evidence,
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
            "limited_evidence": not bool(web_evidence),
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