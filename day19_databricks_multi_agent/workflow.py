import logging

from langgraph.graph import StateGraph, START, END

from state import DataEngineeringState

from supervisor import supervisor_agent

from agents import (
    run_jobs_agent,
    run_runs_agent
)


# ==========================================
# LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(
    filename="day19_workflow.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# ==========================================
# SUPERVISOR NODE
# ==========================================

def supervisor_node(state: DataEngineeringState):

    try:

        logger.info("Supervisor started")

        result = supervisor_agent(state)

        logger.info(
            "Supervisor selected: %s",
            result.get("next_agent")
        )

        return result

    except Exception as error:

        logger.exception("Supervisor failed")

        return {
            "next_agent": "finish",
            "status": "FAILED",
            "errors": [
                str(error)
            ]
        }


# ==========================================
# JOBS AGENT NODE
# ==========================================

def jobs_node(state: DataEngineeringState):

    try:

        logger.info("Jobs Agent started")

        result = run_jobs_agent(
            state["user_query"]
        )

        logger.info("Jobs Agent completed")

        return {
            "agent_result": result,
            "status": "COMPLETED"
        }

    except Exception as error:

        logger.exception("Jobs Agent failed")

        return {
            "agent_result": "Unable to retrieve Databricks jobs.",
            "status": "FAILED",
            "errors": [
                str(error)
            ]
        }


# ==========================================
# RUNS AGENT NODE
# ==========================================

def runs_node(state: DataEngineeringState):

    try:

        logger.info("Runs Agent started")

        result = run_runs_agent(
            state["user_query"]
        )

        logger.info("Runs Agent completed")

        return {
            "agent_result": result,
            "status": "COMPLETED"
        }

    except Exception as error:

        logger.exception("Runs Agent failed")

        return {
            "agent_result": "Unable to retrieve Databricks job runs.",
            "status": "FAILED",
            "errors": [
                str(error)
            ]
        }


# ==========================================
# ROUTING
# ==========================================

def route_to_agent(state: DataEngineeringState):

    if state.get("status") == "FAILED":
        return END

    next_agent = state.get("next_agent")

    if next_agent == "jobs_agent":
        return "jobs_agent"

    if next_agent == "runs_agent":
        return "runs_agent"

    return END


# ==========================================
# BUILD WORKFLOW
# ==========================================

def build_workflow():

    workflow = StateGraph(DataEngineeringState)

    workflow.add_node(
        "supervisor",
        supervisor_node
    )

    workflow.add_node(
        "jobs_agent",
        jobs_node
    )

    workflow.add_node(
        "runs_agent",
        runs_node
    )

    workflow.add_edge(
        START,
        "supervisor"
    )

    workflow.add_conditional_edges(
        "supervisor",
        route_to_agent,
        {
            "jobs_agent": "jobs_agent",
            "runs_agent": "runs_agent",
            END: END
        }
    )

    workflow.add_edge(
        "jobs_agent",
        END
    )

    workflow.add_edge(
        "runs_agent",
        END
    )

    return workflow.compile()


app = build_workflow()
