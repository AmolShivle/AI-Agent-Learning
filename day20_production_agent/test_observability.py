
from observability import (
    log_workflow_start,
    log_workflow_complete,
    log_agent_start,
    log_agent_complete,
    log_error,
    start_timer,
    get_elapsed_time
)


timer = start_timer()

log_workflow_start("List all Databricks jobs")

log_agent_start("jobs_agent")

log_agent_complete(
    "jobs_agent",
    duration=1.25
)

duration = get_elapsed_time(timer)

log_workflow_complete(
    status="COMPLETED",
    duration=duration
)

try:
    raise ValueError("Demo error for observability testing")

except Exception as error:
    log_error("observability_test_error", error)

print("Observability test completed successfully!")
print(f"Execution time: {duration} seconds")
