from state import DataEngineeringState


# Create sample workflow state
sample_state: DataEngineeringState = {

    "user_query": "Analyze my Databricks ETL pipeline failure.",

    "next_agent": "pipeline_agent",

    "data_analysis_result": "",

    "pipeline_analysis_result": "Pipeline execution failed.",

    "root_cause_result": "",

    "quality_result": "",

    "agent_findings": [],

    "final_report": "",

    "errors": [],

    "status": "IN_PROGRESS",

    "metadata": {
        "project": "Data Engineering Assistant",
        "day": 18
    }
}


print("\n===== DAY 18: SHARED STATE TEST =====")

print("User Query:", sample_state["user_query"])

print("Next Agent:", sample_state["next_agent"])

print("Pipeline Result:", sample_state["pipeline_analysis_result"])

print("Workflow Status:", sample_state["status"])

print("\nShared state initialized successfully!")
