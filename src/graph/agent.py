"""LangGraph agent graph definition."""

from langgraph.graph import END, START, StateGraph

from src.nodes.classifier import classify_email
from src.nodes.responder import generate_response
from src.nodes.retriever import retrieve_context
from src.nodes.reviewer import review_gate
from src.nodes.sender import send_response
from src.nodes.scheduler import schedule_followup
from src.schemas.state import AgentState


def _route_after_review(state: AgentState) -> str:
    """Route: if requires_human_review, go to END (manual review); else send."""
    if state["requires_human_review"]:
        return "end_pending_review"
    return "send"


def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    # Register nodes
    graph.add_node("classify", classify_email)
    graph.add_node("retrieve", retrieve_context)
    graph.add_node("respond", generate_response)
    graph.add_node("review", review_gate)
    graph.add_node("send", send_response)
    graph.add_node("scheduler", schedule_followup)

    # Edges
    graph.add_edge(START, "classify")
    graph.add_edge("classify", "retrieve")
    graph.add_edge("retrieve", "respond")
    graph.add_edge("respond", "review")

    # Conditional routing after review
    graph.add_conditional_edges("review", _route_after_review, {
        "send": "send",
        "end_pending_review": END,
    })

    # After sending, schedule any follow-ups
    graph.add_edge("send", "scheduler")
    graph.add_edge("scheduler", END)

    return graph.compile()


# Singleton compiled graph
email_agent = build_graph()
