from workflow import app


def main():

    print("\n======================================")
    print(" DAY 18: MULTI-AGENT DATA ENGINEERING ")
    print(" ASSISTANT")
    print("======================================")

    user_query = input(
        "\nEnter your Data Engineering question: "
    ).strip()

    if not user_query:
        print("Please enter a valid question.")
        return

    initial_state = {
        "user_query": user_query,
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

    # Use a unique thread for this execution
    thread_id = input(
        "\nEnter session ID (or press Enter for a new session): "
    ).strip()

    if not thread_id:
        import uuid
        thread_id = str(uuid.uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        },
        "recursion_limit": 20
    }

    try:

        print("\nExecuting multi-agent workflow...")

        result = app.invoke(
            initial_state,
            config=config
        )

        print("\n========== FINAL REPORT ==========")

        print(result.get("final_report", "No report generated."))

        print("\n========== EXECUTION SUMMARY ==========")

        print("Session ID:", thread_id)

        print("Status:", result.get("status"))

        print(
            "Specialists executed:",
            result.get("routing_count")
        )

        print("Errors:", result.get("errors", []))

    except Exception as error:

        print("\nWorkflow execution failed:", error)


if __name__ == "__main__":
    main()
