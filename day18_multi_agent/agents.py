
from state import DataEngineeringState
from config import llm


# --------------------------------------------------
# COMMON HELPER FUNCTION
# --------------------------------------------------

def run_specialist_agent(agent_name: str, prompt: str) -> str:
    """
    Reusable function to execute specialist agents.
    """

    print(f"\n===== RUNNING {agent_name} =====")

    response = llm.invoke(prompt)

    result = response.content

    print(f"{agent_name} completed successfully!")

    return result


# --------------------------------------------------
# 1. DATA ANALYSIS AGENT
# --------------------------------------------------

def data_analysis_agent(state: DataEngineeringState):

    prompt = f"""
    You are an expert Data Analysis Agent.

    Analyze the user's data engineering request.

    User Request:
    {state.get("user_query", "")}

    Focus on:
    1. Dataset structure
    2. Data volume and trends
    3. Schema-related concerns
    4. Potential analytical insights

    Provide clear and practical findings.
    Do not invent dataset statistics if no data is provided.
    """

    result = run_specialist_agent(
        "DATA ANALYSIS AGENT",
        prompt
    )

    return {
        "data_analysis_result": result
    }


# --------------------------------------------------
# 2. PIPELINE MONITORING AGENT
# --------------------------------------------------

def pipeline_monitoring_agent(state: DataEngineeringState):

    prompt = f"""
    You are an expert Data Pipeline Monitoring Agent.

    Analyze the following pipeline request.

    User Request:
    {state.get("user_query", "")}

    Existing Data Analysis:
    {state.get("data_analysis_result", "")}

    Focus on:
    1. Pipeline execution status
    2. ETL workflow failures
    3. Job execution problems
    4. Performance bottlenecks
    5. Monitoring recommendations

    Do not assume access to live pipeline logs.
    Clearly identify missing information.
    """

    result = run_specialist_agent(
        "PIPELINE MONITORING AGENT",
        prompt
    )

    return {
        "pipeline_analysis_result": result
    }


# --------------------------------------------------
# 3. ROOT CAUSE ANALYSIS AGENT
# --------------------------------------------------

def root_cause_agent(state: DataEngineeringState):

    prompt = f"""
    You are an expert Data Engineering Root Cause Analysis Agent.

    Investigate the possible causes of the reported issue.

    User Request:
    {state.get("user_query", "")}

    Data Analysis Findings:
    {state.get("data_analysis_result", "")}

    Pipeline Analysis Findings:
    {state.get("pipeline_analysis_result", "")}

    Focus on:
    1. Possible technical root causes
    2. Dependency failures
    3. Data-related failures
    4. Infrastructure or configuration issues
    5. Recommended troubleshooting steps

    Separate confirmed facts from hypotheses.
    Do not claim a cause is confirmed without evidence.
    """

    result = run_specialist_agent(
        "ROOT CAUSE ANALYSIS AGENT",
        prompt
    )

    return {
        "root_cause_result": result
    }


# --------------------------------------------------
# 4. DATA QUALITY AGENT
# --------------------------------------------------

def data_quality_agent(state: DataEngineeringState):

    prompt = f"""
    You are an expert Data Quality Agent.

    Evaluate the data quality concerns in this request.

    User Request:
    {state.get("user_query", "")}

    Data Analysis Findings:
    {state.get("data_analysis_result", "")}

    Pipeline Analysis Findings:
    {state.get("pipeline_analysis_result", "")}

    Root Cause Findings:
    {state.get("root_cause_result", "")}

    Focus on:
    1. Missing or null values
    2. Duplicate records
    3. Schema inconsistencies
    4. Invalid or unexpected values
    5. Data validation recommendations

    Do not claim to have inspected actual records.
    Identify which checks require access to the data.
    """

    result = run_specialist_agent(
        "DATA QUALITY AGENT",
        prompt
    )

    return {
        "quality_result": result
    }
