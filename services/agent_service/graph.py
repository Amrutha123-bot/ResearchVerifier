from langgraph.graph import StateGraph, START, END
from services.agent_service.state import AgentState
from services.agent_service.nodes import (
    retrieve_node,
    verify_node,
    web_search_node,
)


def route_after_verification(state: AgentState) -> str:
    if (
        state["verdict"] == "not_enough_info"
        and not state.get("web_search_attempted", False)
    ):
        return "web_search"

    return END


def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("retrieve", retrieve_node)
    graph.add_node("verify", verify_node)
    graph.add_node("web_search", web_search_node)

    graph.add_edge(START, "retrieve")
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