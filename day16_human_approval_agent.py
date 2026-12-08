import os
from dotenv import load_dotenv
from typing import TypedDict, Optional

from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from langgraph.graph import StateGraph, START, END
# from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command

import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver



# ----------------------------------
# 1. Initialize LLM
# ----------------------------------

load_dotenv()

if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY environment variable is not set.")

llm = ChatOpenAI(
    model="gpt-5.5",
    temperature=0
)


# ----------------------------------
# 2. Define Shared State
# ----------------------------------

class DataEngineeringState(TypedDict):
    user_query: str
    pipeline_name: str
    pipeline_status: str
    approval_status: str
    execution_result: str
    final_answer: str
    data_quality_report: str
    investigation_summary: str

# ----------------------------------
# 3. Initialize Memory
# ----------------------------------

# memory = InMemorySaver()

conn = sqlite3.connect(
    "day16_workflow_memory.sqlite",
    check_same_thread=False
)

memory = SqliteSaver(conn)
memory.setup()



# ----------------------------------
# 4. Pipeline Status Tool
# ----------------------------------

@tool
def get_pipeline_status(pipeline_name: str) -> str:
    """
    Get the current execution status of a data pipeline.

    Args:
        pipeline_name: Name of the pipeline.
    """

    pipeline_statuses = {
        "customer_pipeline": "FAILED",
        "orders_pipeline": "RUNNING",
        "product_pipeline": "SUCCESS"
    }

    status = pipeline_statuses.get(
        pipeline_name.lower()
    )

    if status is None:
        return f"Pipeline '{pipeline_name}' not found."

    return (
        f"Pipeline: {pipeline_name}\n"
        f"Status: {status}"
    )



# ----------------------------------
# 6. Data Quality Validation Tool
# ----------------------------------

@tool
def validate_data_quality(table_name: str) -> str:
    """
    Validate a table for missing values and duplicates.

    Args:
        table_name: Name of the table to validate.
    """

    quality_results = {
        "customers": {
            "total_records": 10000,
            "null_records": 125,
            "duplicate_records": 45
        },
        "orders": {
            "total_records": 50000,
            "null_records": 20,
            "duplicate_records": 10
        }
    }

    result = quality_results.get(
        table_name.lower()
    )

    if result is None:
        return f"No quality report found for {table_name}."

    return (
        f"Table: {table_name}\n"
        f"Total Records: {result['total_records']}\n"
        f"NULL Records: {result['null_records']}\n"
        f"Duplicate Records: {result['duplicate_records']}"
    )



# ----------------------------------
# 7. Pipeline Restart Tool
# ----------------------------------

@tool
def restart_pipeline(pipeline_name: str) -> str:
    """
    Simulate restarting a failed data pipeline.

    This is a mock operation and does not restart
    any real Databricks or Azure pipeline.

    Args:
        pipeline_name: Name of the pipeline.
    """

    if pipeline_name.lower() != "customer_pipeline":
        return (
            f"Restart not permitted for {pipeline_name}. "
            "Only customer_pipeline is configured "
            "for this simulation."
        )

    return (
        f"Pipeline '{pipeline_name}' restart "
        "simulation completed successfully."
    )


# ----------------------------------
# 8. Register Data Engineering Tools
# ----------------------------------

data_engineering_tools = [get_pipeline_status, validate_data_quality, restart_pipeline]



# ----------------------------------
# 9. Test Data Engineering Tools
# ----------------------------------

def test_data_engineering_tools():

    print("\n===== PIPELINE STATUS =====")

    result = get_pipeline_status.invoke({
        "pipeline_name": "customer_pipeline"
    })

    print(result)


    print("\n===== DATA QUALITY VALIDATION =====")

    result = validate_data_quality.invoke({
        "table_name": "customers"
    })

    print(result)


    print("\n===== PIPELINE RESTART SIMULATION =====")

    result = restart_pipeline.invoke({
        "pipeline_name": "customer_pipeline"
    })

    print(result)



# ----------------------------------
# 10. Create Data Engineering Agent
# ----------------------------------

data_engineering_agent = create_agent(

    model=llm,

    tools=[get_pipeline_status, validate_data_quality],

    system_prompt="""
    You are an expert Data Engineering Assistant.

    You have access to these tools:

    1. get_pipeline_status
       Checks the current status of a data pipeline.

    2. validate_data_quality
       Checks NULL records and duplicate records.

    3. restart_pipeline
       Simulates restarting a failed pipeline.

    Instructions:

    - Use get_pipeline_status when the user asks
      about pipeline execution status.

    - Use validate_data_quality when the user asks
      about data quality.

    - Never call restart_pipeline automatically.
      Pipeline restarts require human approval.
      Explain that approval is required instead.

    - Always report actual tool results.
    - Never invent pipeline statuses or data quality
      results.
    - Provide clear and structured answers.
    """
)


# ----------------------------------
# 11. Test Data Engineering Agent
# ----------------------------------

def test_data_engineering_agent():

    test_questions = [

        "Check the status of customer_pipeline",

        "Validate data quality for customers table",

        "What is the status of product_pipeline?"

    ]

    for question in test_questions:

        print("\n=================================")

        print("User:", question)

        response = data_engineering_agent.invoke({

            "messages": [
                HumanMessage(content=question)
            ]

        })

        print("\nAssistant:")

        print(response["messages"][-1].content)


def investigate_failure_node(state: DataEngineeringState):

    try:
        print("\n===== FAILURE INVESTIGATION =====")

        result = validate_data_quality.invoke({
            "table_name": "customers"
        })

        print(result)

        return {
            "data_quality_report": result,
            "investigation_summary": (
                "Failure investigation completed."
            )
        }

    except Exception as error:

        return {
            "data_quality_report": "Data quality validation failed.",
            "investigation_summary": str(error)
        }



# ==========================================
# STEP 12: HUMAN-IN-THE-LOOP APPROVAL
# ==========================================

# Step 1: Check pipeline status
def check_pipeline_node(state: DataEngineeringState):

    try:
        pipeline_name = state["pipeline_name"]

        result = get_pipeline_status.invoke({
            "pipeline_name": pipeline_name
        })

        print("\n===== PIPELINE STATUS CHECK =====")
        print(result)

        if "Status: FAILED" in result:
            status = "FAILED"
        elif "Status: RUNNING" in result:
            status = "RUNNING"
        elif "Status: SUCCESS" in result:
            status = "SUCCESS"
        else:
            status = "NOT_FOUND"

        return {
            "pipeline_status": status,
            "execution_result": result
        }

    except Exception as error:

        print("Pipeline check error:", error)

        return {
            "pipeline_status": "ERROR",
            "execution_result": str(error)
        }

    
# Step 2: Decide whether approval is required
def route_after_check(state: DataEngineeringState):

    if state["pipeline_status"] == "FAILED":
        return "approval"

    return "finish"


# Step 3: Pause and request human approval
def approval_node(state: DataEngineeringState):

    decision = interrupt({
        "message": (
            f"Pipeline '{state['pipeline_name']}' has FAILED. "
            "Do you approve restarting it?"
        ),
        "pipeline_name": state["pipeline_name"],
        "pipeline_status": state["pipeline_status"],
        "options": ["approve", "reject"]
    })

    return {
        "approval_status": str(decision).strip().lower()
    }


# Step 4: Route based on human decision
def route_after_approval(state: DataEngineeringState):

    if state["approval_status"] == "approve":
        return "restart"

    return "finish"


# Step 5: Restart only after approval
def restart_node(state: DataEngineeringState):

    if state["approval_status"] != "approve":
        return {
            "execution_result": "Restart blocked: approval not received."
        }

    try:
        result = restart_pipeline.invoke({
            "pipeline_name": state["pipeline_name"]
        })

        print("\n===== PIPELINE RESTART =====")
        print(result)

        return {
            "execution_result": result
        }

    except Exception as error:

        print("Pipeline restart error:", error)

        return {
            "execution_result": (
                f"Restart failed: {str(error)}"
            )
        }

# Step 6: Prepare final response
# def finish_node(state: DataEngineeringState):

#     status = state["pipeline_status"]
#     approval = state["approval_status"]

#     if status == "FAILED" and approval == "approve":
#         message = (
#             f"Pipeline: {state['pipeline_name']}\n"
#             "Original Status: FAILED\n"
#             "Human Approval: APPROVED\n"
#             f"Execution Result: {state['execution_result']}"
#         )

#     elif status == "FAILED":
#         message = (
#             f"Pipeline: {state['pipeline_name']}\n"
#             "Original Status: FAILED\n"
#             "Human Approval: REJECTED\n"
#             "Pipeline restart was not performed."
#         )

#     elif status == "NOT_FOUND":
#         message = (
#             f"Pipeline '{state['pipeline_name']}' was not found. "
#             "No restart was performed."
#         )

#     else:
#         message = (
#             f"Pipeline: {state['pipeline_name']}\n"
#             f"Current Status: {status}\n"
#             "No restart was required."
#         )

#     return {"final_answer": message}


def finish_node(state: DataEngineeringState):

    status = state["pipeline_status"]
    approval = state["approval_status"]

    if status == "FAILED" and approval == "approve":

        message = (
            f"Pipeline: {state['pipeline_name']}\n"
            f"Original Status: {status}\n"
            f"Human Approval: APPROVED\n"
            f"Data Quality Report:\n"
            f"{state['data_quality_report']}\n"
            f"Restart Result:\n"
            f"{state['execution_result']}"
        )

    elif status == "FAILED":

        message = (
            f"Pipeline: {state['pipeline_name']}\n"
            f"Original Status: FAILED\n"
            f"Human Approval: REJECTED\n"
            f"Data Quality Report:\n"
            f"{state['data_quality_report']}\n"
            "Pipeline restart was not performed."
        )

    elif status == "NOT_FOUND":

        message = (
            f"Pipeline '{state['pipeline_name']}' was not found."
        )

    elif status == "ERROR":

        message = (
        f"Pipeline: {state['pipeline_name']}\n"
        "Pipeline status check failed.\n"
        f"Error: {state['execution_result']}"
    )

    else:

        message = (
            f"Pipeline: {state['pipeline_name']}\n"
            f"Current Status: {status}\n"
            "No restart was required."
        )

    return {"final_answer": message}


# Step 7: Build the LangGraph workflow
def build_hitl_workflow():

    workflow = StateGraph(DataEngineeringState)

    workflow.add_node("investigate_failure", investigate_failure_node)

    workflow.add_node("check_pipeline", check_pipeline_node)
    workflow.add_node("approval", approval_node)
    workflow.add_node("restart", restart_node)
    workflow.add_node("finish", finish_node)

    workflow.add_edge(START, "check_pipeline")

    # workflow.add_conditional_edges(
    #     "check_pipeline",
    #     route_after_check,
    #     {
    #         "approval": "approval",
    #         "finish": "finish"
    #     }
    # )

    workflow.add_conditional_edges(
    "check_pipeline",
    route_after_check,
    {
        "approval": "investigate_failure",
        "finish": "finish"
    }
    )

    workflow.add_edge(
    "investigate_failure",
    "approval"
    )

    workflow.add_conditional_edges(
        "approval",
        route_after_approval,
        {
            "restart": "restart",
            "finish": "finish"
        }
    )

    workflow.add_edge("restart", "finish")
    workflow.add_edge("finish", END)

    return workflow.compile(checkpointer=memory)


def test_hitl_workflow():

    app = build_hitl_workflow()

    initial_state = {
        "user_query": "Check and restart customer_pipeline if approved",
        "pipeline_name": "customer_pipeline",
        "pipeline_status": "",
        "approval_status": "",
        "execution_result": "",
        "final_answer": "",
        "data_quality_report": "",
        "investigation_summary": ""
    }

    # A stable thread ID is required to resume the paused workflow.
    config = {
        "configurable": {
            "thread_id": "day16_persistent_session_001"
        }
    }

    print("\n===== STARTING HITL WORKFLOW =====")

    # First invocation pauses at interrupt()
    result = app.invoke(initial_state, config=config)

    interrupts = result.get("__interrupt__", [])

    if interrupts:

        print("\n===== HUMAN APPROVAL REQUIRED =====")

        for item in interrupts:
            print(item.value)

        while True:
            decision = input(
                "\nApprove pipeline restart? (approve/reject): "
            ).strip().lower()

            if decision in ["approve", "reject"]:
                break

            print("Please enter either 'approve' or 'reject'.")

        # Resume the same workflow with the human decision.
        result = app.invoke(
    Command(resume="approve"),
    config={
        "configurable": {
            "thread_id": "day16_persistent_session_001"
            }
        }
    )

    print(result["final_answer"])



# ----------------------------------
# . Main Program
# ----------------------------------

if __name__ == "__main__":

    print("=" * 55)

    print("Day 16 - Human-in-the-Loop Data Engineering Agent")

    # print("Environment setup successful!")

    print("=" * 55)

    # test_data_engineering_agent()
    test_hitl_workflow()
