from supervisor import supervisor_agent
from state import DataEngineeringState


# Test user request
sample_state: DataEngineeringState = {
    "user_query": (
        "My Databricks ETL pipeline failed "
        "during the data loading stage. "
        "Help me investigate the failure."
    ),
    "data_analysis_result": "",
    "pipeline_analysis_result": "",
    "root_cause_result": "",
    "quality_result": "",
    "next_agent": ""
}


print("\n===== DAY 18: SUPERVISOR AGENT TEST =====")

result = supervisor_agent(sample_state)

# Update shared state
sample_state.update(result)

print("\n===== SUPERVISOR DECISION =====")
print("User Query:", sample_state["user_query"])
print("Selected Agent:", sample_state["next_agent"])

print("\nSupervisor Agent test completed successfully!")
