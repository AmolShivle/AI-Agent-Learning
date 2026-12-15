
from agents import (
    data_analysis_agent,
    pipeline_monitoring_agent,
    root_cause_agent,
    data_quality_agent
)

from state import DataEngineeringState


# Initial shared state
sample_state: DataEngineeringState = {
    "user_query": (
        "Analyze my Databricks ETL pipeline failure. "
        "The pipeline failed during the data loading stage."
    ),
    "data_analysis_result": "",
    "pipeline_analysis_result": "",
    "root_cause_result": "",
    "quality_result": ""
}


print("\n===== DAY 18: SPECIALIST AGENT TEST =====")


# 1. Data Analysis Agent
result = data_analysis_agent(sample_state)
sample_state.update(result)


# 2. Pipeline Monitoring Agent
result = pipeline_monitoring_agent(sample_state)
sample_state.update(result)


# 3. Root Cause Agent
result = root_cause_agent(sample_state)
sample_state.update(result)


# 4. Data Quality Agent
result = data_quality_agent(sample_state)
sample_state.update(result)


# Display final results
print("\n===== SPECIALIST AGENT RESULTS =====")

print("\nDATA ANALYSIS:")
print(sample_state["data_analysis_result"])

print("\nPIPELINE ANALYSIS:")
print(sample_state["pipeline_analysis_result"])

print("\nROOT CAUSE ANALYSIS:")
print(sample_state["root_cause_result"])

print("\nDATA QUALITY:")
print(sample_state["quality_result"])

print("\nAll four specialist agents executed successfully!")
