import logging

from langgraph.graph import StateGraph, START, END

from state import DataEngineeringState
from supervisor import supervisor_agent

from agents_factory import (
    run_jobs_agent,
    run_runs_agent,
    run_analysis_agent
)


from observability import (
    log_event,
    log_error,
    log_agent_start,
    log_agent_complete,
    start_timer,
    get_elapsed_time
)


logging.basicConfig(
    filename="logs/day20_workflow.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# ==========================================
# SUPERVISOR NODE
# ==========================================


def supervisor_node(state: DataEngineeringState):

    timer = start_timer()
    log_agent_start("supervisor")

    try:
        result = supervisor_agent(state)

        duration = get_elapsed_time(timer)

        log_agent_complete(
            "supervisor",
            duration,
            status="COMPLETED"
        )

        return {
            **result,
            "status": "COMPLETED"
        }

    except Exception as error:

        duration = get_elapsed_time(timer)

        log_error("supervisor_failed", error)

        log_agent_complete(
            "supervisor",
            duration,
            status="FAILED"
        )

        return {
            "status": "FAILED",
            "workflow_status": "FAILED",
            "last_error": str(error),
            "errors": state.get("errors", []) + [str(error)]
        }


# ==========================================
# JOBS NODE
# ==========================================


def jobs_node(state: DataEngineeringState):

    timer = start_timer()
    log_agent_start("jobs_agent")

    try:
        user_query = state.get("user_query", "")

        result = run_jobs_agent(user_query)

        duration = get_elapsed_time(timer)

        log_agent_complete(
            "jobs_agent",
            duration,
            status="COMPLETED"
        )

        return {
            "agent_result": result,
            "final_response": result,
            "current_agent": "jobs_agent",
            "agent_history": state.get("agent_history", []) + ["jobs_agent"],
            "status": "COMPLETED"
        }

    except Exception as error:

        duration = get_elapsed_time(timer)

        log_error("jobs_agent_failed", error)

        log_agent_complete(
            "jobs_agent",
            duration,
            status="FAILED"
        )

        return {
            "status": "FAILED",
            "workflow_status": "FAILED",
            "last_error": str(error),
            "errors": state.get("errors", []) + [str(error)]
        }


# ==========================================
# RUNS NODE
# ==========================================


def runs_node(state: DataEngineeringState):

    timer = start_timer()
    log_agent_start("runs_agent")

    try:
        user_query = state.get("user_query", "")

        result = run_runs_agent(user_query)

        duration = get_elapsed_time(timer)

        log_agent_complete(
            "runs_agent",
            duration,
            status="COMPLETED"
        )

        return {
            "agent_result": result,
            "current_agent": "runs_agent",
            "agent_history": state.get("agent_history", []) + ["runs_agent"],
            "status": "COMPLETED"
        }

    except Exception as error:

        duration = get_elapsed_time(timer)

        log_error("runs_agent_failed", error)

        log_agent_complete(
            "runs_agent",
            duration,
            status="FAILED"
        )

        return {
            "status": "FAILED",
            "workflow_status": "FAILED",
            "last_error": str(error),
            "errors": state.get("errors", []) + [str(error)]
        }



# ==========================================
# ANALYSIS NODE
# ==========================================


def analysis_node(state: DataEngineeringState):

    timer = start_timer()
    log_agent_start("analysis_agent")

    try:
        user_query = state.get("user_query", "")
        execution_results = state.get("agent_result", "")

        result = run_analysis_agent(
            user_query,
            execution_results
        )

        duration = get_elapsed_time(timer)

        log_agent_complete(
            "analysis_agent",
            duration,
            status="COMPLETED"
        )

        return {
            "analysis_result": result,
            "final_response": result,
            "current_agent": "analysis_agent",
            "agent_history": state.get("agent_history", []) + ["analysis_agent"],
            "status": "COMPLETED"
        }

    except Exception as error:

        duration = get_elapsed_time(timer)

        log_error("analysis_agent_failed", error)

        log_agent_complete(
            "analysis_agent",
            duration,
            status="FAILED"
        )

        return {
            "status": "FAILED",
            "workflow_status": "FAILED",
            "last_error": str(error),
            "errors": state.get("errors", []) + [str(error)]
        }


# ==========================================
# FINAL NODE
# ==========================================

def finalize_node(state: DataEngineeringState):

    if state.get("status") == "FAILED":

        final_response = (
            "Workflow failed: "
            + state.get("last_error", "Unknown error")
        )

        workflow_status = "FAILED"

    else:

        final_response = state.get("final_response") or (
            state.get("agent_result", "No result returned.")
        )

        workflow_status = "COMPLETED"

    logger.info("Workflow finished: %s", workflow_status)

    return {
        "final_response": final_response,
        "workflow_status": workflow_status
    }


# ==========================================
# ROUTING FUNCTIONS
# ==========================================

def route_from_supervisor(state: DataEngineeringState):

    if state.get("status") == "FAILED":
        return "finalize"

    if state.get("next_agent") == "runs_agent":
        return "runs_agent"

    return "jobs_agent"


def route_after_runs(state: DataEngineeringState):

    if state.get("status") == "FAILED":
        return "finalize"

    query = state.get("user_query", "").lower()

    analysis_keywords = [
        "analyse",
        "analyze",
        "analysis",
        "why",
        "failure",
        "failures",
        "root cause"
    ]

    if any(word in query for word in analysis_keywords):
        return "analysis_agent"

    return "finalize"


# ==========================================
# BUILD GRAPH
# ==========================================

def build_workflow():

    graph = StateGraph(DataEngineeringState)

    graph.add_node("supervisor", supervisor_node)
    graph.add_node("jobs_agent", jobs_node)
    graph.add_node("runs_agent", runs_node)
    graph.add_node("analysis_agent", analysis_node)
    graph.add_node("finalize", finalize_node)

    graph.add_edge(START, "supervisor")

    graph.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        {
            "jobs_agent": "jobs_agent",
            "runs_agent": "runs_agent",
            "finalize": "finalize"
        }
    )

    graph.add_conditional_edges(
        "runs_agent",
        route_after_runs,
        {
            "analysis_agent": "analysis_agent",
            "finalize": "finalize"
        }
    )

    graph.add_edge("jobs_agent", "finalize")
    graph.add_edge("analysis_agent", "finalize")
    graph.add_edge("finalize", END)

    return graph.compile()


app = build_workflow()
