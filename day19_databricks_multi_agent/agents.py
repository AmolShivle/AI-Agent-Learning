from langchain.agents import create_agent

from config import llm

from databricks_tools import (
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
    You are a Databricks Jobs Specialist Agent.

    Your responsibilities:
    1. List available Databricks jobs.
    2. Retrieve details of a specific job.
    3. Use the available Databricks tools to retrieve real information.
    4. Never invent job IDs, job names, or job details.
    5. Present the results clearly.
    """
)


# ==========================================
# JOB RUNS AGENT
# ==========================================

runs_agent = create_agent(
    model=llm,

    tools=[
        list_databricks_job_runs
    ],

    system_prompt="""
    You are a Databricks Job Runs Specialist Agent.

    Your responsibilities:
    1. Retrieve recent job runs.
    2. Analyze run execution status.
    3. Identify successful and failed runs.
    4. Explain life cycle state and result state.
    5. Never invent execution results.
    6. Use actual Databricks API tool responses.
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
