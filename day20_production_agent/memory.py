import re
from pathlib import Path

from langchain_core.messages import HumanMessage, AIMessage
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, START, END

from state import DataEngineeringState


# SQLite database location
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "day20_checkpoints.sqlite"

# Same thread ID = same conversation
THREAD_ID = "demo_thread_001"


def assistant_node(state: DataEngineeringState):
    """
    Simple demonstration node that reads previous messages
    and retrieves a previously mentioned Databricks job ID.
    """

    messages = state.get("messages", [])

    # Latest user message
    latest_message = messages[-1].content

    response = ""

    if "what job id" in latest_message.lower():

        job_id = None

        # Search previous human messages
        for message in messages[:-1]:

            if isinstance(message, HumanMessage):

                match = re.search(
                    r"\b\d{10,}\b",
                    str(message.content)
                )

                if match:
                    job_id = match.group()
                    break

        if job_id:
            response = (
                f"You previously mentioned Databricks "
                f"Job ID: {job_id}"
            )
        else:
            response = (
                "I could not find a previously mentioned job ID."
            )

    else:
        response = (
            "I have saved this conversation context. "
            "You can ask me about details mentioned earlier."
        )

    return {
        "messages": [AIMessage(content=response)],
        "final_response": response,
        "current_agent": "memory_demo"
    }


def build_memory_graph(checkpointer):

    builder = StateGraph(DataEngineeringState)

    builder.add_node("assistant", assistant_node)

    builder.add_edge(START, "assistant")
    builder.add_edge("assistant", END)

    return builder.compile(checkpointer=checkpointer)


def main():

    print("\n=== Day 20 Persistent Memory Demo ===")

    user_input = input("\nYou: ").strip()

    if not user_input:
        print("Please enter a message.")
        return

    config = {
        "configurable": {
            "thread_id": THREAD_ID
        }
    }

    # Keep the SQLite connection open while using the graph
    with SqliteSaver.from_conn_string(
        str(DB_PATH)
    ) as checkpointer:

        graph = build_memory_graph(checkpointer)

        result = graph.invoke(
            {
                "user_query": user_input,
                "messages": [
                    HumanMessage(content=user_input)
                ]
            },
            config=config
        )

        print("\nDEBUG - Returned state:", result)

        assistant_response = result.get("final_response")

        if not assistant_response:
            messages = result.get("messages", [])

        if messages:
            assistant_response = messages[-1].content
        else:
            assistant_response = "No response was generated."

        print("\nAssistant:", assistant_response)

    print("\nSQLite database:", DB_PATH)


if __name__ == "__main__":
    main()
