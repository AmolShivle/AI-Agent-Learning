from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.sqlite import SqliteSaver

import sqlite3

from databricks_tools import run_databricks_job


class ApprovalState(TypedDict, total=False):

    job_id: int

    approval_status: str

    execution_result: str


def request_approval(state: ApprovalState):

    job_id = state["job_id"]

    decision = interrupt({
        "message": "Human approval required before running Databricks job.",
        "job_id": job_id,
        "action": "run_databricks_job"
    })

    if decision is True:
        return {
            "approval_status": "APPROVED"
        }

    return {
        "approval_status": "REJECTED"
    }


def execute_job(state: ApprovalState):

    if state.get("approval_status") != "APPROVED":
        return {
            "execution_result": "Execution blocked."
        }

    result = run_databricks_job.invoke({
        "job_id": state["job_id"]
    })

    return {
        "execution_result": result
    }


def route_after_approval(state: ApprovalState):

    if state.get("approval_status") == "APPROVED":
        return "execute_job"

    return END


def build_approval_workflow(checkpointer):

    workflow = StateGraph(ApprovalState)

    workflow.add_node(
        "request_approval",
        request_approval
    )

    workflow.add_node(
        "execute_job",
        execute_job
    )

    workflow.add_edge(
        START,
        "request_approval"
    )

    workflow.add_conditional_edges(
        "request_approval",
        route_after_approval,
        {
            "execute_job": "execute_job",
            END: END
        }
    )

    workflow.add_edge(
        "execute_job",
        END
    )

    return workflow.compile(
        checkpointer=checkpointer
    )


def create_approval_app():

    connection = sqlite3.connect(
        "day19_approval.sqlite",
        check_same_thread=False
    )

    checkpointer = SqliteSaver(connection)

    checkpointer.setup()

    app = build_approval_workflow(checkpointer)

    return app, connection


if __name__ == "__main__":

    app, connection = create_approval_app()

    try:

        job_id = int(
            input("Enter Databricks Job ID: ")
        )

        config = {
            "configurable": {
                "thread_id": "day19_approval_session_001"
            }
        }

        initial_state = {
            "job_id": job_id,
            "approval_status": "PENDING",
            "execution_result": ""
        }

        print("\nRequesting human approval...")

        result = app.invoke(
            initial_state,
            config=config
        )

        if result.get("__interrupt__"):

            approval_request = result["__interrupt__"][0].value

            print("\n===== APPROVAL REQUEST =====")
            print(approval_request)

            answer = input(
                "\nApprove this job execution? (yes/no): "
            ).strip().lower()

            approved = answer == "yes"

            result = app.invoke(
                Command(resume=approved),
                config=config
            )

        print("\n===== FINAL APPROVAL RESULT =====")
        print(result)

    finally:
        connection.close()
