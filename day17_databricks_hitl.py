
from typing import TypedDict, Any
from uuid import uuid4

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.sqlite import SqliteSaver

from day17_databricks_agent import run_databricks_job


# --------------------------------------------------
# 1. DEFINE WORKFLOW STATE
# --------------------------------------------------

class DatabricksJobState(TypedDict, total=False):
    job_id: int
    approved: bool
    decision: str
    execution_result: Any
    status: str


# --------------------------------------------------
# 2. HUMAN APPROVAL NODE
# --------------------------------------------------

def human_approval(state: DatabricksJobState):

    job_id = state["job_id"]

    decision = interrupt({
        "message": "Human approval required before executing Databricks job.",
        "job_id": job_id
    })

    approved = str(decision).strip().lower() in [
        "yes", "y", "approve"
    ]

    return {
        "approved": approved,
        "decision": str(decision)
    }


# --------------------------------------------------
# 3. EXECUTE DATBRICKS JOB
# --------------------------------------------------

def execute_databricks_job(state: DatabricksJobState):

    job_id = state["job_id"]

    print("\nExecuting Databricks job...")

    result = run_databricks_job(job_id)

    print("\nDatabricks API response:")
    print(result)

    return {
        "execution_result": result,
        "status": "SUBMITTED"
    }


# --------------------------------------------------
# 4. HANDLE REJECTED REQUEST
# --------------------------------------------------

def reject_execution(state: DatabricksJobState):

    print("\nJob execution rejected by human approval.")

    return {
        "status": "REJECTED",
        "execution_result": None
    }


# --------------------------------------------------
# 5. CONDITIONAL ROUTING
# --------------------------------------------------

def approval_router(state: DatabricksJobState):

    if state.get("approved"):
        return "execute"

    return "reject"


# --------------------------------------------------
# 6. BUILD LANGGRAPH WORKFLOW
# --------------------------------------------------

builder = StateGraph(DatabricksJobState)

builder.add_node("human_approval", human_approval)
builder.add_node("execute_job", execute_databricks_job)
builder.add_node("reject_job", reject_execution)

builder.add_edge(START, "human_approval")

builder.add_conditional_edges(
    "human_approval",
    approval_router,
    {
        "execute": "execute_job",
        "reject": "reject_job"
    }
)

builder.add_edge("execute_job", END)
builder.add_edge("reject_job", END)


# --------------------------------------------------
# 7. RUN WORKFLOW WITH SQLITE CHECKPOINTING
# --------------------------------------------------

def main():

    print("\n===== DAY 17: DATABRICKS HITL AGENT =====")

    try:
        job_id = int(input("\nEnter Databricks Job ID: "))

        if job_id <= 0:
            raise ValueError("Job ID must be a positive integer.")

        thread_id = f"databricks-job-{job_id}-{uuid4().hex[:8]}"

        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        with SqliteSaver.from_conn_string(
            "day17_hitl.sqlite"
        ) as checkpointer:

            graph = builder.compile(
                checkpointer=checkpointer
            )

            print("\nStarting LangGraph workflow...")

            # First invocation pauses at the approval node.
            result = graph.invoke(
                {"job_id": job_id},
                config=config
            )

            interrupts = result.get("__interrupt__", [])

            if interrupts:

                approval_details = interrupts[0].value

                print("\n===== HUMAN APPROVAL REQUIRED =====")
                print("Job ID:", approval_details["job_id"])
                print(approval_details["message"])

                decision = input(
                    "\nDo you approve this job execution? (yes/no): "
                ).strip().lower()

                while decision not in ["yes", "y", "no", "n"]:
                    decision = input(
                        "Please enter yes or no: "
                    ).strip().lower()

                # Resume the paused workflow with human decision.
                result = graph.invoke(
                    Command(resume=decision),
                    config=config
                )

            print("\n===== WORKFLOW RESULT =====")
            print("Job ID:", result.get("job_id"))
            print("Status:", result.get("status"))

            if result.get("execution_result"):
                print(
                    "Execution response:",
                    result["execution_result"]
                )

    except ValueError as error:
        print("Invalid input:", error)

    except Exception as error:
        print("\nWorkflow execution failed:", error)


if __name__ == "__main__":
    main()
