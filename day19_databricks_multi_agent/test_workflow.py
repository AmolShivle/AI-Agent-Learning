from workflow import app


def main():

    print("\n===== DAY 19 WORKFLOW TEST =====")

    user_query = input(
        "\nAsk your Databricks assistant: "
    )

    initial_state = {
        "user_query": user_query,
        "next_agent": "",
        "agent_result": "",
        "status": "STARTED",
        "errors": []
    }

    result = app.invoke(initial_state)

    print("\n===== FINAL RESULT =====")

    print(result.get("agent_result", "No result returned."))

    print("\n===== WORKFLOW STATUS =====")

    print(result.get("status"))

    if result.get("errors"):

        print("\n===== ERRORS =====")

        for error in result["errors"]:
            print(error)


if __name__ == "__main__":
    main()
