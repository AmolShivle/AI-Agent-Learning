import logging
import sqlite3
import time

from typing import Literal

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

from state import DataEngineeringState

from agents import (
    data_analysis_agent,
    pipeline_monitoring_agent,
    root_cause_agent,
    data_quality_agent
)

from supervisor import supervisor_agent


# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler("day18_workflow.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# SAFE SPECIALIST EXECUTION
# --------------------------------------------------

def execute_agent_safely(
    agent_function,
    state: DataEngineeringState,
    result_key: str,
    agent_name: str
):
    """
    Executes an agent with exception handling
    and execution-time logging.
    """

    start_time = time.perf_counter()

    logger.info("Starting %s", agent_name)

    try:
        result = agent_function(state)

        elapsed = time.perf_counter() - start_time

        logger.info(
            "%s completed successfully in %.2f seconds",
            agent_name,
            elapsed
        )

        return {
            result_key: result[result_key],
            "routing_count": state.get("routing_count", 0) + 1
        }

    except Exception as error:

        elapsed = time.perf_counter() - start_time

        error_message = (
            f"{agent_name} failed: {str(error)}"
        )

        logger.exception(
            "%s failed after %.2f seconds",
            agent_name,
            elapsed
        )

        # Store failure in the corresponding result field
        # so the supervisor does not repeatedly select it.
        return {
            result_key: error_message,
            "routing_count": state.get("routing_count", 0) + 1,
            "errors": state.get("errors", []) + [error_message]
        }


# --------------------------------------------------
# SPECIALIST NODE WRAPPERS
# --------------------------------------------------

def run_data_analysis(state: DataEngineeringState):

    return execute_agent_safely(
        data_analysis_agent,
        state,
        "data_analysis_result",
        "Data Analysis Agent"
    )


def run_pipeline_monitoring(state: DataEngineeringState):

    return execute_agent_safely(
        pipeline_monitoring_agent,
        state,
        "pipeline_analysis_result",
        "Pipeline Monitoring Agent"
    )


def run_root_cause(state: DataEngineeringState):

    return execute_agent_safely(
        root_cause_agent,
        state,
        "root_cause_result",
        "Root Cause Agent"
    )


def run_data_quality(state: DataEngineeringState):

    return execute_agent_safely(
        data_quality_agent,
        state,
        "quality_result",
        "Data Quality Agent"
    )


# --------------------------------------------------
# SUPERVISOR NODE WITH ERROR HANDLING
# --------------------------------------------------

def run_supervisor(state: DataEngineeringState):

    try:

        return supervisor_agent(state)

    except Exception as error:

        error_message = (
            f"Supervisor Agent failed: {str(error)}"
        )

        logger.exception("Supervisor Agent failed")

        return {
            "next_agent": "finish",
            "errors": state.get("errors", []) + [error_message]
        }


# --------------------------------------------------
# CONDITIONAL ROUTING
# --------------------------------------------------

def route_to_agent(
    state: DataEngineeringState
) -> Literal[
    "data_analysis",
    "pipeline_monitoring",
    "root_cause",
    "data_quality",
    "finish"
]:

    if state.get("routing_count", 0) >= 4:
        logger.warning("Maximum specialist execution limit reached")
        return "finish"

    decision = state.get("next_agent", "finish")

    logger.info("Routing decision: %s", decision)

    return decision


# --------------------------------------------------
# FINALIZE WORKFLOW
# --------------------------------------------------

def finalize_workflow(state: DataEngineeringState):

    errors = state.get("errors", [])

    status = (
        "COMPLETED_WITH_ERRORS"
        if errors
        else "COMPLETED"
    )

    report = f"""
    Data Engineering Assistant - Final Report

    User Request:
    {state.get("user_query", "")}

    Data Analysis:
    {state.get("data_analysis_result", "")}

    Pipeline Analysis:
    {state.get("pipeline_analysis_result", "")}

    Root Cause Analysis:
    {state.get("root_cause_result", "")}

    Data Quality:
    {state.get("quality_result", "")}

    Errors:
    {errors}

    Workflow Status:
    {status}
    """

    logger.info("Workflow finished with status: %s", status)

    return {
        "status": status,
        "final_report": report
    }


# --------------------------------------------------
# BUILD LANGGRAPH WORKFLOW
# --------------------------------------------------

def build_workflow(checkpointer=None):

    builder = StateGraph(DataEngineeringState)

    # Register nodes
    builder.add_node("supervisor", run_supervisor)

    builder.add_node("data_analysis", run_data_analysis)

    builder.add_node(
        "pipeline_monitoring",
        run_pipeline_monitoring
    )

    builder.add_node("root_cause", run_root_cause)

    builder.add_node("data_quality", run_data_quality)

    builder.add_node("finalize", finalize_workflow)

    # Starting point
    builder.add_edge(START, "supervisor")

    # Conditional routing
    builder.add_conditional_edges(
        "supervisor",
        route_to_agent,
        {
            "data_analysis": "data_analysis",
            "pipeline_monitoring": "pipeline_monitoring",
            "root_cause": "root_cause",
            "data_quality": "data_quality",
            "finish": "finalize"
        }
    )

    # Return to supervisor after specialist execution
    builder.add_edge("data_analysis", "supervisor")

    builder.add_edge("pipeline_monitoring", "supervisor")

    builder.add_edge("root_cause", "supervisor")

    builder.add_edge("data_quality", "supervisor")

    # Finish workflow
    builder.add_edge("finalize", END)

    return builder.compile(checkpointer=checkpointer)


# --------------------------------------------------
# SQLITE PERSISTENT CHECKPOINTING
# --------------------------------------------------

# Keep the connection open while the application runs.
sqlite_connection = sqlite3.connect(
    "day18_memory.sqlite",
    check_same_thread=False
)

checkpointer = SqliteSaver(sqlite_connection)

# Initialize checkpoint tables
checkpointer.setup()

# Compile workflow with persistent memory
app = build_workflow(checkpointer=checkpointer)

logger.info("LangGraph workflow compiled with SQLite checkpointing.")
