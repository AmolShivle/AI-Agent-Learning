import requests

from langchain.tools import tool
from retry_handler import retry

from config import DATABRICKS_HOST, DATABRICKS_TOKEN

import logging
import time

from requests.exceptions import HTTPError, RequestException




# Common Databricks API headers
HEADERS = {
    "Authorization": f"Bearer {DATABRICKS_TOKEN}",
    "Content-Type": "application/json"
}

@retry(
    max_attempts=3,
    initial_delay=1,
    backoff_factor=2,
    exceptions=(requests.RequestException,)
)


def databricks_api_get(endpoint: str, params: dict = None):
    """
    Reusable Databricks GET API helper.

    Retries temporary network failures and HTTP 429/5xx errors.
    Does not retry permanent HTTP errors.
    """

    url = f"{DATABRICKS_HOST.rstrip('/')}{endpoint}"

    max_attempts = 3

    for attempt in range(1, max_attempts + 1):

        try:

            logger.info(
                "Databricks GET request: %s | Attempt: %s",
                endpoint,
                attempt
            )

            response = requests.get(
                url,
                headers=HEADERS,
                params=params,
                timeout=30
            )

            response.raise_for_status()

            data = response.json()

            logger.info(
                "Databricks GET successful: %s",
                endpoint
            )

            return data

        except HTTPError as error:

            status_code = error.response.status_code

            retryable = (
                status_code == 429 or status_code >= 500
            )

            if not retryable:

                error_details = error.response.text[:1000]

                logger.error(
                    "Permanent Databricks HTTP error: %s | Details: %s",
                    status_code,
                    error_details
                )

                raise RuntimeError(
                    f"Databricks API HTTP error: {status_code} | "
                    f"Details: {error_details}"
                ) from error


            logger.warning(
                "Temporary HTTP error: %s | Attempt: %s",
                status_code,
                attempt
            )

        except RequestException as error:

            logger.warning(
                "Databricks network error | Attempt: %s | %s",
                attempt,
                error
            )

        except ValueError as error:

            logger.exception(
                "Databricks returned invalid JSON"
            )

            raise RuntimeError(
                "Databricks API returned invalid JSON."
            ) from error

        if attempt < max_attempts:

            delay = 2 ** attempt

            logger.info(
                "Retrying after %s seconds",
                delay
            )

            time.sleep(delay)

    logger.error(
        "Databricks API failed after %s attempts",
        max_attempts
    )

    raise RuntimeError(
        f"Databricks API failed after {max_attempts} attempts."
    )


@tool
def list_databricks_jobs(limit: int = 10) -> str:
    """
    List jobs available in the Databricks workspace.

    Use this tool when the user asks to see available jobs.
    """

    if not 1 <= limit <= 100:
        return "Error: limit must be between 1 and 100."

    data = databricks_api_get(
        "/api/2.2/jobs/list",
        params={"limit": limit}
    )

    jobs = data.get("jobs", [])

    if not jobs:
        return "No Databricks jobs found."

    results = []

    for job in jobs:
        settings = job.get("settings") or {}

        results.append({
            "job_id": job.get("job_id"),
            "job_name": settings.get("name", "Unnamed Job"),
            "creator": job.get("creator_user_name")
        })

    return str(results)


@tool
def get_databricks_job(job_id: int) -> str:
    """
    Get details of a Databricks job using its job ID.

    Use this tool when the user asks about a specific job.
    """

    data = databricks_api_get(
        "/api/2.2/jobs/get",
        params={"job_id": job_id}
    )

    return str(data)


@tool
def list_databricks_job_runs(
    job_id: int,
    limit: int = 5
) -> str:
    """
    List recent runs for a specific Databricks job.

    Use this tool when the user asks about run history,
    successful runs, failed runs, or pipeline execution status.
    """

    if not 1 <= limit <= 100:
        return "Error: limit must be between 1 and 100."

    data = databricks_api_get(
        "/api/2.2/jobs/runs/list",
        params={
            "job_id": job_id,
            "limit": limit
        }
    )

    runs = data.get("runs", [])

    if not runs:
        return f"No runs found for job ID {job_id}."

    results = []

    for run in runs:
        state = run.get("state") or {}

        results.append({
            "run_id": run.get("run_id"),
            "job_id": run.get("job_id"),
            "run_name": run.get("run_name"),
            "life_cycle_state": state.get("life_cycle_state"),
            "result_state": state.get("result_state"),
            "start_time": run.get("start_time")
        })

    return str(results)




@tool
def run_databricks_job(job_id: int) -> str:
    """
    Trigger a Databricks job using its job ID.

    This tool performs a write operation.
    It must only be called after explicit human approval
    through the LangGraph approval workflow.
    """

    if job_id <= 0:
        return "Error: job_id must be a positive integer."

    url = (
        f"{DATABRICKS_HOST.rstrip('/')}"
        "/api/2.2/jobs/run-now"
    )

    try:
        response = requests.post(
            url,
            headers=HEADERS,
            json={"job_id": job_id},
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        return (
            f"Databricks job submitted successfully.\n"
            f"Job ID: {job_id}\n"
            f"Run ID: {data.get('run_id')}"
        )

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Databricks job execution failed: {error}"
        ) from error

    except ValueError as error:
        raise RuntimeError(
            "Databricks API returned invalid JSON."
        ) from error


# Tools available to our AI agents
DATABRICKS_TOOLS = [
    list_databricks_jobs,
    get_databricks_job,
    list_databricks_job_runs
]

#logging configuration
logging.basicConfig(
    filename="day19_agent.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)