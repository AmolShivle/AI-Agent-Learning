from state import create_initial_state
from workflow import app


def main():

    print("\n===================================")
    print(" DAY 20 - PRODUCTION DATA AGENT")
    print("===================================")

    user_query = input("\nYou: ").strip()

    if not user_query:
        print("Please enter a valid question.")
        return

    initial_state = create_initial_state(user_query)

    print("\nExecuting multi-agent workflow...\n")

    try:

        result = app.invoke(initial_state)

        print("\n===================================")
        print(" FINAL RESPONSE")
        print("===================================")

        print(result.get(
            "final_response",
            "No response generated."
        ))

        print("\nWorkflow Status:",
              result.get("workflow_status"))

        print("Agent History:",
              result.get("agent_history"))

    except Exception as error:

        print("\nWorkflow execution failed:", str(error))


if __name__ == "__main__":
    main()
