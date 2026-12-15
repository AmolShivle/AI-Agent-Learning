
from workflow import app
from state import DataEngineeringState


# --------------------------------------------------
# INITIAL STATE
# --------------------------------------------------

initial_state: DataEngineeringState = {

    "user_query": (
        "My Databricks ETL pipeline failed during "
        "the data loading stage. Investigate the "
        "pipeline failure, possible root causes, "
        "and potential data quality issues."
    ),

    "next_agent": "",

    "data_analysis_result": "",

    "pipeline_analysis_result": "",

    "root_cause_result": "",

    "quality_result": "",

    "agent_findings": [],

    "final_report": "",

    "errors": [],

    "status": "IN_PROGRESS",

    "routing_count": 0,

    "metadata": {
        "project": "Day 18 Multi-Agent Assistant",
        "platform": "Databricks"
    }
}


# --------------------------------------------------
# THREAD CONFIGURATION
# --------------------------------------------------

config = {
    "configurable": {
        "thread_id": "day18_session_001"
    },
    "recursion_limit": 20
}


# --------------------------------------------------
# EXECUTE WORKFLOW
# --------------------------------------------------

print("\n===== DAY 18: PRODUCTION WORKFLOW TEST =====")

result = app.invoke(
    initial_state,
    config=config
)


# --------------------------------------------------
# DISPLAY RESULTS
# --------------------------------------------------

print("\n===== FINAL WORKFLOW REPORT =====")

print(result.get("final_report", ""))

print("\n===== EXECUTION SUMMARY =====")

print("Workflow Status:", result.get("status"))

print(
    "Specialist Agents Executed:",
    result.get("routing_count")
)

print("Errors:", result.get("errors"))

print("\nWorkflow execution completed!")


# --------------------------------------------------
# VERIFY SQLITE CHECKPOINT
# --------------------------------------------------

saved_state = app.get_state(config)

print("\n===== SQLITE CHECKPOINT VERIFICATION =====")

print("Checkpoint exists:", saved_state.values is not None)

print(
    "Saved workflow status:",
    saved_state.values.get("status")
)

print(
    "Saved thread ID:",
    config["configurable"]["thread_id"]
)