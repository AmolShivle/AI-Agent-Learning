
from retry_handler import retry

attempt_counter = {"count": 0}


@retry(
    max_attempts=3,
    initial_delay=1,
    backoff_factor=2,
    exceptions=(ValueError,)
)
def unreliable_function():

    attempt_counter["count"] += 1

    print(f"Executing attempt: {attempt_counter['count']}")

    if attempt_counter["count"] < 3:
        raise ValueError("Simulated temporary failure")

    return "SUCCESS"


if __name__ == "__main__":

    result = unreliable_function()

    print("\nFinal Result:", result)
    print("Total Attempts:", attempt_counter["count"])
