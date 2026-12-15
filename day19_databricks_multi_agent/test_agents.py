from agents import (
    run_jobs_agent,
    run_runs_agent
)


def main():

    print("\n===== DAY 19: TOOL-CALLING AGENT TEST =====")

    # Test 1: Jobs Agent
    print("\n===== TEST 1: JOBS AGENT =====")

    question_1 = "List the available Databricks jobs."

    result_1 = run_jobs_agent(question_1)

    print(result_1)

    # Test 2: Runs Agent
    # print("\n===== TEST 2: RUNS AGENT =====")

    # question_2 = (
    #     "Show me the latest 5 runs for Databricks "
    #     "job ID 419067038790481. "
    #     "Explain their execution status."
    # )

    # result_2 = run_runs_agent(question_2)

    # print(result_2)


if __name__ == "__main__":
    main()
