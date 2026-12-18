
from datetime import datetime, timezone
from typing import TypedDict, Annotated, Any

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class DataEngineeringState(TypedDict, total=False):
    """Shared state for the Day 20 production agent."""

    user_query: str

    messages: Annotated[list[AnyMessage], add_messages]

    current_agent: str
    next_agent: str
    agent_history: list[str]

    job_data: list[dict[str, Any]]
    run_data: list[dict[str, Any]]

    agent_result: str
    analysis_result: str
    final_response: str

    workflow_status: str
    status: str
    retry_count: int

    errors: list[str]
    last_error: str

    metadata: dict[str, Any]


def create_initial_state(user_query: str) -> DataEngineeringState:

    return {
        "user_query": user_query,
        "messages": [],
        "current_agent": "supervisor",
        "next_agent": "",
        "agent_history": [],
        "job_data": [],
        "run_data": [],
        "agent_result": "",
        "analysis_result": "",
        "final_response": "",
        "workflow_status": "STARTED",
        "status": "STARTED",
        "retry_count": 0,
        "errors": [],
        "last_error": "",
        "metadata": {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "application": "day20_production_agent"
        }
    }
