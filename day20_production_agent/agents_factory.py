from langchain.agents import create_agent

from config import llm

from tools.databricks_tools import (
    list_databricks_jobs,
    get_databricks_job,
    list_databricks_job_runs
)


# ==========================================
# JOBS AGENT
# ==========================================

jobs_agent = create_agent(
    model=llm,
    tools=[
        list_databricks_jobs,
        get_databricks_job
    ],
    system_prompt="""
    You are a Databricks Jobs Specialist.

    Responsibilities:
    1. List available Databricks jobs.
    2. Retrieve details of specific jobs.
    3. Always use actual Databricks tools.
    4. Never invent job information.
    5. Present clear results.
    """
)


# ==========================================
# RUNS AGENT
# ==========================================

runs_agent = create_agent(
    model=llm,
    tools=[
        list_databricks_job_runs
    ],
    system_prompt="""
    You are a Databricks Runs Specialist.

    Responsibilities:
    1. Retrieve recent job runs.
    2. Identify successful and failed executions.
    3. Explain lifecycle and result states.
    4. Never invent execution results.
    5. Use actual Databricks tool responses.
    """
)


# ==========================================
# AGENT EXECUTION FUNCTIONS
# ==========================================

def run_jobs_agent(user_query: str) -> str:

    response = jobs_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": user_query
            }
        ]
    })

    return response["messages"][-1].content


def run_runs_agent(user_query: str) -> str:

    response = runs_agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": user_query
            }
        ]
    })

    return response["messages"][-1].content


# ==========================================
# ANALYSIS AGENT
# ==========================================

def run_analysis_agent(
    user_query: str,
    execution_results: str
) -> str:

    prompt = f"""
    You are a Databricks Execution Analysis Specialist.

    Analyse the actual execution information below.

    User request:
    {user_query}

    Databricks execution information:
    {execution_results}

    Instructions:
    1. Identify successful and failed executions.
    2. Explain the available execution states.
    3. Identify errors only when the supplied information contains them.
    4. Do not invent root causes.
    5. If information is insufficient, clearly say so.
    """

    response = llm.invoke(prompt)

    return response.content
