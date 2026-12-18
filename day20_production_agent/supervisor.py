
from config import llm


def supervisor_agent(state):

    user_query = state.get("user_query", "")

    prompt = f"""
    You are a supervisor for a Databricks AI assistant.

    Select exactly one specialist.

    Available specialists:

    jobs_agent:
    - List Databricks jobs.
    - Get details of a specific job.

    runs_agent:
    - Retrieve job run history.
    - Check execution status.
    - Find successful or failed runs.
    - Analyse recent executions.

    Return ONLY:
    jobs_agent
    or
    runs_agent

    User request:
    {user_query}
    """

    response = llm.invoke(prompt)

    decision = response.content.strip().lower()

    if "runs_agent" in decision:
        decision = "runs_agent"

    elif "jobs_agent" in decision:
        decision = "jobs_agent"

    else:
        query = user_query.lower()

        run_keywords = [
            "run",
            "runs",
            "execution",
            "successful",
            "failed",
            "failure",
            "history",
            "status",
            "analyse",
            "analyze"
        ]

        decision = (
            "runs_agent"
            if any(word in query for word in run_keywords)
            else "jobs_agent"
        )

    print(f"\nSupervisor selected: {decision}")

    return {
        "next_agent": decision,
        "current_agent": "supervisor",
        "agent_history": (
            state.get("agent_history", []) + ["supervisor"]
        )
    }
