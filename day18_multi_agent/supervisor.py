from state import DataEngineeringState
from config import llm


def supervisor_agent(state: DataEngineeringState):
    """
    Selects the next specialist agent based on
    the user's request and existing findings.
    """

    user_query = state.get("user_query", "")

    # Identify agents that have already completed their work
    completed_agents = []

    if state.get("data_analysis_result"):
        completed_agents.append("data_analysis")

    if state.get("pipeline_analysis_result"):
        completed_agents.append("pipeline_monitoring")

    if state.get("root_cause_result"):
        completed_agents.append("root_cause")

    if state.get("quality_result"):
        completed_agents.append("data_quality")

    prompt = f"""
    You are the Supervisor of a Data Engineering
    Multi-Agent Assistant.

    User request:
    {user_query}

    Available specialist agents:

    1. data_analysis:
       Dataset structure, schema, data volume and trends.

    2. pipeline_monitoring:
       ETL execution, job status, pipeline failures
       and performance.

    3. root_cause:
       Investigating errors and possible failure causes.

    4. data_quality:
       Null values, duplicates and data validation.

    5. finish:
       Use when the request has been sufficiently addressed.

    Agents already completed:
    {completed_agents}

    Existing findings:
    Data analysis: {state.get("data_analysis_result", "")}
    Pipeline analysis: {state.get("pipeline_analysis_result", "")}
    Root cause: {state.get("root_cause_result", "")}
    Data quality: {state.get("quality_result", "")}

    Instructions:
    - Do not select an agent that has already completed.
    - Select only agents relevant to the user's request.
    - You may select another specialist if additional
      analysis is genuinely needed.
    - Select finish when the request has been sufficiently
      addressed or no relevant specialist remains.

    Return exactly one option:
    data_analysis
    pipeline_monitoring
    root_cause
    data_quality
    finish

    Return only the option. No explanation.
    """

    print("\n===== SUPERVISOR DECISION =====")

    response = llm.invoke(prompt)

    decision = response.content.strip().lower()

    valid_agents = {
        "data_analysis",
        "pipeline_monitoring",
        "root_cause",
        "data_quality",
        "finish"
    }

    if decision not in valid_agents:
        print("Invalid decision. Using finish.")
        decision = "finish"

    # Prevent completed agents from running again
    if decision in completed_agents:
        print("Agent already completed. Selecting finish.")
        decision = "finish"

    print("Selected Agent:", decision)

    return {
        "next_agent": decision
    }
