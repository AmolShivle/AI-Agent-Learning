from config import llm


def supervisor_agent(state):

    user_query = state.get("user_query", "")

    prompt = f"""
    You are a supervisor for a Databricks assistant.

    Choose exactly one specialist based on the user's request.

    Available specialists:

    1. jobs_agent:
       Use for listing Databricks jobs or retrieving job details.

    2. runs_agent:
       Use for retrieving job runs, run history,
       execution status, successful runs or failed runs.

    Return ONLY one of these values:
    jobs_agent
    runs_agent

    User question:
    {user_query}
    """

    response = llm.invoke(prompt)

    decision = response.content.strip().lower()

    # Validate the supervisor decision
    if "runs_agent" in decision:
        decision = "runs_agent"

    elif "jobs_agent" in decision:
        decision = "jobs_agent"

    else:
        # Simple keyword-based fallback
        query = user_query.lower()

        run_keywords = [
            "run",
            "runs",
            "execution",
            "successful",
            "failed",
            "history",
            "status"
        ]

        if any(word in query for word in run_keywords):
            decision = "runs_agent"
        else:
            decision = "jobs_agent"

    print(f"\nSupervisor selected: {decision}")

    return {
        "next_agent": decision
    }
