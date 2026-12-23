import sys
from pathlib import Path

# Locate the Day 20 project directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]

DAY20_PATH = PROJECT_ROOT / "day20_production_agent"

# Add Day 20 to Python import path
if str(DAY20_PATH) not in sys.path:
    sys.path.insert(0, str(DAY20_PATH))

# Import existing Day 20 workflow and state initializer
from workflow import app as agent_workflow
from state import create_initial_state


def execute_agent(user_query: str) -> dict:
    """
    Execute the Day 20 LangGraph workflow.

    Args:
        user_query: User's question or instruction.

    Returns:
        Dictionary containing workflow response and status.
    """

    initial_state = create_initial_state(user_query)

    result = agent_workflow.invoke(initial_state)

    return {
        "query": user_query,
        "response": result.get("final_response", "No response generated."),
        "workflow_status": result.get("workflow_status", "UNKNOWN"),
        "agent_history": result.get("agent_history", []),
        "errors": result.get("errors", [])
    }
