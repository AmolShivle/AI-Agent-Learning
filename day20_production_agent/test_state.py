from langchain_core.messages import HumanMessage, AIMessage

from state import create_initial_state, DataEngineeringState
from langgraph.graph.message import add_messages


def test_initial_state():

    state = create_initial_state(
        "Analyse latest Databricks job failures"
    )

    assert state["user_query"] == (
        "Analyse latest Databricks job failures"
    )

    assert state["current_agent"] == "supervisor"

    assert state["workflow_status"] == "STARTED"

    assert state["job_data"] == []

    assert state["run_data"] == []

    assert state["retry_count"] == 0

    print("Initial state test passed!")


def test_message_reducer():

    existing_messages = [
        HumanMessage(content="Check Databricks jobs")
    ]

    new_messages = [
        AIMessage(content="I will check the jobs")
    ]

    updated_messages = add_messages(
        existing_messages,
        new_messages
    )

    assert len(updated_messages) == 2

    print("Message reducer test passed!")


if __name__ == "__main__":

    test_initial_state()

    test_message_reducer()
