"""MCP server exposing Research Verifier read-only tools."""

from mcp.server.fastmcp import FastMCP

from services.agent_service.retrieval import retrieve_evidence
from services.agent_service.web_search import web_search as run_web_search
from services.agent_service.verification import verify_claim as run_verify_claim
from services.mcp_server.write_tools import (
    add_document as request_add_document,
    delete_document as request_delete_document,
    correct_verdict as request_correct_verdict,
)

mcp = FastMCP("Research Verifier")


def validate_query(query: str) -> str:
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must not be blank.")
    if len(query) > 2000:
        raise ValueError("Query must not exceed 2000 characters.")
    return query.strip()


def validate_limit(limit: int) -> int:
    if type(limit) is not int or not 1 <= limit <= 10:
        raise ValueError("Limit must be an integer between 1 and 10.")
    return limit


@mcp.tool()
def search_docs(
    query: str,
    limit: int = 5,
    document_id: str | None = None,
) -> dict:
    """Search indexed documents and return ranked evidence."""
    query = validate_query(query)
    limit = validate_limit(limit)

    if document_id is not None:
        if not isinstance(document_id, str) or not document_id.strip():
            raise ValueError("document_id must be a non-empty string.")
        document_id = document_id.strip()

    evidence = retrieve_evidence(
        query=query,
        limit=limit,
        document_id=document_id,
    )

    return {"count": len(evidence), "evidence": evidence}


@mcp.tool()
def web_search(query: str, limit: int = 5) -> dict:
    """Search the web through Tavily and return filtered evidence."""
    query = validate_query(query)
    limit = validate_limit(limit)

    evidence = run_web_search(query=query, limit=limit)
    return {"count": len(evidence), "evidence": evidence}


@mcp.tool()
def verify_claim(claim: str, limit: int = 5) -> dict:
    """Verify a claim using retrieved document evidence."""
    claim = validate_query(claim)
    limit = validate_limit(limit)

    return run_verify_claim(claim=claim, limit=limit)

@mcp.tool()
def add_document(filename: str, content_base64: str) -> dict:
    """Request PDF ingestion, subject to human approval."""
    return request_add_document(filename, content_base64)


@mcp.tool()
def delete_document(document_id: str) -> dict:
    """Request document deletion, subject to human approval."""
    return request_delete_document(document_id)


@mcp.tool()
def correct_verdict(
    claim_id: str,
    label: str,
    explanation: str,
) -> dict:
    """Request a verdict correction, subject to human approval."""
    return request_correct_verdict(claim_id, label, explanation)


if __name__ == "__main__":
    mcp.run(transport="stdio")
