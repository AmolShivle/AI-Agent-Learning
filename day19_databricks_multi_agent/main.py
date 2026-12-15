from workflow import app


def main():

    print("\n========================================")
    print("  DAY 19: DATABRICKS AI AGENT ASSISTANT")
    print("========================================")

    print("\nAvailable capabilities:")
    print("1. List Databricks jobs")
    print("2. Get Databricks job details")
    print("3. View recent job runs")
    print("4. Analyze job execution status")

    print("\nType 'exit' to quit.")

    while True:

        user_query = input(
            "\nAsk your Databricks assistant: "
        ).strip()

        if user_query.lower() in ["exit", "quit"]:
            print("\nThank you for using Day 19 AI Assistant!")
            break

        if not user_query:
            print("Please enter a valid question.")
            continue

        initial_state = {
            "user_query": user_query,
            "next_agent": "",
            "agent_result": "",
            "status": "STARTED",
            "errors": []
        }

        print("\nProcessing your request...")

        try:

            result = app.invoke(initial_state)

            print("\n========== AI AGENT RESPONSE ==========")

            print(
                result.get(
                    "agent_result",
                    "No response generated."
                )
            )

            print("\nWorkflow Status:")
            print(result.get("status", "UNKNOWN"))

            if result.get("errors"):

                print("\nErrors:")

                for error in result["errors"]:
                    print(error)

        except Exception as error:

            print("\nAgent execution failed.")

            print(f"Error: {error}")


if __name__ == "__main__":
    main()
