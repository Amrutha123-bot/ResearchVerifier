from langgraph.graph import StateGraph, START, END

from services.agent_service.state import AgentState
from services.agent_service.nodes import (
    retrieve_node,
    verify_node,
    web_search_node,
    academic_search_node,
)


SUPPORTED_SOURCES = {"document", "web", "academic"}


def route_before_retrieval(state: AgentState) -> str:
    selected_sources = state.get("selected_sources")

    if selected_sources is None:
        return "retrieve"

    if not selected_sources:
        raise ValueError("At least one evidence source must be selected.")

    unsupported = set(selected_sources) - SUPPORTED_SOURCES

    if unsupported:
        raise ValueError(
            f"Unsupported evidence sources: {sorted(unsupported)}"
        )

    if "academic" in selected_sources:
        return "academic_search"

    if "document" not in selected_sources and "web" in selected_sources:
        return "web_search"

    return "retrieve"


def route_after_academic_search(state: AgentState) -> str:
    selected_sources = state.get("selected_sources", [])

    if "document" in selected_sources:
        return "retrieve"

    if "web" in selected_sources:
        return "web_search"

    return "verify"


def route_after_verification(state: AgentState) -> str:
    selected_sources = state.get("selected_sources")

    web_allowed = (
        selected_sources is None
        or "web" in selected_sources
    )

    if (
        web_allowed
        and state["verdict"] == "not_enough_info"
        and not state.get("web_search_attempted", False)
    ):
        return "web_search"

    return END


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("retrieve", retrieve_node)
    graph.add_node("verify", verify_node)
    graph.add_node("web_search", web_search_node)
    graph.add_node("academic_search", academic_search_node)

    graph.add_conditional_edges(
        START,
        route_before_retrieval,
        {
            "retrieve": "retrieve",
            "web_search": "web_search",
            "academic_search": "academic_search",
        },
    )

    graph.add_conditional_edges(
        "academic_search",
        route_after_academic_search,
        {
            "retrieve": "retrieve",
            "web_search": "web_search",
            "verify": "verify",
        },
    )

    graph.add_edge("retrieve", "verify")

    graph.add_conditional_edges(
        "verify",
        route_after_verification,
        {
            "web_search": "web_search",
            END: END,
        },
    )

    graph.add_edge("web_search", "verify")

    return graph.compile()


agent_graph = build_graph()