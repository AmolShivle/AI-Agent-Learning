import os
import json
import requests
from dotenv import load_dotenv

import time
from requests.exceptions import (
    Timeout,
    ConnectionError,
    HTTPError
)

# ==========================================
# CONFIGURATION
# ==========================================

load_dotenv()

DATABRICKS_HOST = os.getenv("DATABRICKS_HOST", "").strip().rstrip("/")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN", "").strip()

JOB_ID = 419067038790481
DEBUG_API = True


# ==========================================
# CONFIGURATION VALIDATION
# ==========================================

def validate_databricks_config():

    print("\n===== DATABRICKS CONFIGURATION =====")

    if not DATABRICKS_HOST:
        raise ValueError("DATABRICKS_HOST is missing in .env")

    if not DATABRICKS_TOKEN:
        raise ValueError("DATABRICKS_TOKEN is missing in .env")

    if not DATABRICKS_HOST.startswith("https://"):
        raise ValueError("DATABRICKS_HOST must start with https://")

    print("Workspace URL: Configured")
    print("Authentication token: Configured")
    print("Token value: Hidden")
    print("\nConfiguration validation successful!")



def retry_databricks_api(
    api_function,
    max_retries=3,
    delay=2
):
    """
    Retry temporary Databricks API failures.
    """

    for attempt in range(1, max_retries + 1):

        try:
            return api_function()

        except (Timeout, ConnectionError) as error:

            print(
                f"Temporary API error. "
                f"Attempt {attempt}/{max_retries}: {error}"
            )

            if attempt == max_retries:
                raise

            time.sleep(delay * attempt)

        except HTTPError as error:

            status_code = (
                error.response.status_code
                if error.response is not None
                else None
            )

            # Retry only server-side errors.
            if status_code is None or status_code < 500:
                raise

            print(
                f"Databricks server error. "
                f"Attempt {attempt}/{max_retries}"
            )

            if attempt == max_retries:
                raise

            time.sleep(delay * attempt)



# ==========================================
# COMMON API HELPER
# Databricks API GET  Helper
# ==========================================

def databricks_api_get(endpoint, params=None):

    url = f"{DATABRICKS_HOST}{endpoint}"

    headers = {
        "Authorization": f"Bearer {DATABRICKS_TOKEN}",
        "Content-Type": "application/json"
    }

    try:

        response = requests.get(
            url,
            headers=headers,
            params=params,
            timeout=30,
            allow_redirects=False
        )

        if DEBUG_API:
            print("\n===== API DEBUG INFORMATION =====")
            print("HTTP Status:", response.status_code)
            print("Content Type:", response.headers.get("Content-Type"))
            print("Response URL:", response.url)

        if response.is_redirect:
            raise RuntimeError(
                "Databricks redirected the API request. "
                f"Location: {response.headers.get('Location')}"
            )

        if response.status_code >= 400:

            if DEBUG_API:
                print("Error response:", response.text[:1000])

            response.raise_for_status()

        if not response.text.strip():
            raise RuntimeError("Databricks returned an empty response.")

        result = response.json()

        if not isinstance(result, dict):
            raise RuntimeError(
                f"Expected dictionary, received {type(result).__name__}"
            )

        if DEBUG_API:
            print("\n===== API RESPONSE VALIDATION =====")
            print("Response type:", type(result).__name__)
            print("Response preview:", str(result)[:1000])

        return result

    except requests.exceptions.Timeout as error:
        raise RuntimeError(f"Databricks request timed out: {error}") from error

    except requests.exceptions.ConnectionError as error:
        raise RuntimeError(f"Unable to connect to Databricks: {error}") from error

    except requests.exceptions.HTTPError as error:
        raise RuntimeError(f"Databricks HTTP error: {error}") from error

    except requests.exceptions.RequestException as error:
        raise RuntimeError(f"Databricks request failed: {error}") from error

    except ValueError as error:
        raise RuntimeError("Databricks returned invalid JSON.") from error



# ==========================================
# Databricks API POST Helper
# ==========================================

def databricks_api_post(endpoint, payload=None):

    if not DATABRICKS_HOST or not DATABRICKS_TOKEN:
        raise RuntimeError("Databricks configuration is missing.")

    url = f"{DATABRICKS_HOST}{endpoint}"

    headers = {
        "Authorization": f"Bearer {DATABRICKS_TOKEN}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            json=payload or {},
            timeout=30,
            allow_redirects=False
        )

        if response.is_redirect:
            raise RuntimeError("Databricks redirected the API request.")

        response.raise_for_status()

        result = response.json()

        if not isinstance(result, dict):
            raise RuntimeError("Unexpected Databricks API response.")

        return result

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Databricks POST API request failed: {error}"
        ) from error

    except requests.exceptions.Timeout:
        raise RuntimeError("Databricks API request timed out.")

    except requests.exceptions.ConnectionError:
    
        raise RuntimeError("Unable to connect to Databricks.")

    except requests.exceptions.HTTPError as error:
        status_code = os.error.response.status_code

        if status_code == 401:
            raise RuntimeError("Invalid or expired Databricks token.")

        elif status_code == 403:
            raise RuntimeError("Insufficient Databricks permissions.")

        elif status_code == 404:
            raise RuntimeError("Requested Databricks resource not found.")

        else:
            raise RuntimeError(
                f"Databricks API returned HTTP {status_code}."
            )

    except ValueError:
            raise RuntimeError("Databricks returned an invalid JSON response.")


def validate_job_id(job_id):

    if not isinstance(job_id, int):
        raise ValueError("Job ID must be an integer.")

    if job_id <= 0:
        raise ValueError("Job ID must be positive.")

    return job_id


# ==========================================
# COMMON RESPONSE HELPERS
# ==========================================

def get_dict(data, key):

    value = data.get(key)

    return value if isinstance(value, dict) else {}


def extract_run_status(run):

    state = get_dict(run, "state")
    status = get_dict(run, "status")
    termination = get_dict(status, "termination_details")

    lifecycle = (
        state.get("life_cycle_state")
        or status.get("state")
        or "Not available"
    )

    result = (
        state.get("result_state")
        or termination.get("code")
        or "Not available"
    )

    message = (
        state.get("state_message")
        or termination.get("message")
        or ""
    )

    return {
        "life_cycle_state": lifecycle,
        "result_state": result,
        "state_message": message
    }


def print_run_summary(run):

    run_status = extract_run_status(run)

    print("------------------------------")
    print("Run ID       :", run.get("run_id"))
    print("Job ID       :", run.get("job_id"))
    print("Run Name     :", run.get("run_name"))
    print("Life Cycle   :", run_status["life_cycle_state"])
    print("Result       :", run_status["result_state"])



# ==========================================
# TOOL 1: LIST DATABRICKS JOBS
# ==========================================

def list_databricks_jobs(limit=10):

    print("\n===== FETCHING DATABRICKS JOBS =====")

    result = databricks_api_get(
        "/api/2.2/jobs/list",
        params={"limit": limit}
    )

    jobs = result.get("jobs") or []

    if not isinstance(jobs, list):
        raise RuntimeError("Unexpected jobs response format.")

    if not jobs:
        print("No jobs found in this workspace.")
        return result

    print(f"\nTotal jobs returned: {len(jobs)}")

    for job in jobs:

        if not isinstance(job, dict):
            continue

        settings = get_dict(job, "settings")

        print("------------------------------")
        print("Job ID   :", job.get("job_id"))
        print("Job Name :", settings.get("name", "Unnamed Job"))

    return result


# ==========================================
# TOOL 2: GET DATABRICKS JOB DETAILS
# ==========================================

def get_databricks_job_details(job_id):

    print("\n===== GETTING JOB DETAILS =====")

    result = databricks_api_get(
        "/api/2.2/jobs/get",
        params={"job_id": job_id}
    )

    settings = get_dict(result, "settings")

    print("Job ID   :", result.get("job_id"))
    print("Job Name :", settings.get("name", "Unnamed Job"))
    print("Creator  :", result.get("creator_user_name"))
    print("Run As   :", result.get("run_as_user_name"))

    return result


# ==========================================
# COMMON JOB RUN FETCHER
# ==========================================

def fetch_databricks_job_runs(job_id, limit=5):

    result = databricks_api_get(
        "/api/2.2/jobs/runs/list",
        params={
            "job_id": job_id,
            "limit": limit
        }
    )

    runs = result.get("runs") or []

    if not isinstance(runs, list):
        raise RuntimeError("Unexpected job runs response format.")

    return runs


# ==========================================
# TOOL 3: LIST JOB RUNS
# ==========================================

def list_databricks_job_runs(job_id, limit=5):

    print("\n===== LISTING JOB RUNS =====")

    runs = fetch_databricks_job_runs(job_id, limit)

    if not runs:
        print("No runs found for this job.")
        return []

    print(f"Total runs returned: {len(runs)}")

    for run in runs:

        if isinstance(run, dict):
            print_run_summary(run)

    return runs


# ==========================================
# TOOL 4: GET SPECIFIC RUN DETAILS
# ==========================================

def get_databricks_run_details(run_id):

    print("\n===== GETTING RUN DETAILS =====")

    result = databricks_api_get(
        "/api/2.2/jobs/runs/get",
        params={"run_id": run_id}
    )

    print_run_summary(result)

    run_status = extract_run_status(result)

    print("State Message:", run_status["state_message"])

    return result


# ==========================================
# TOOL 5: CHECK LATEST JOB STATUS
# ==========================================

def get_latest_job_status(job_id):

    print("\n===== CHECKING LATEST JOB STATUS =====")

    runs = fetch_databricks_job_runs(job_id, limit=1)

    if not runs:
        print("No runs found for this job.")
        return None

    latest_run = runs[0]

    print_run_summary(latest_run)

    return latest_run

# ==========================================
# TOOL 6: RUN DATABRICKS JOB
# ==========================================

def run_databricks_job(job_id: int):

    job_id = validate_job_id(job_id)

    return databricks_api_post(
        "/api/2.2/jobs/run-now",
        payload={"job_id": job_id}
    )


# ==========================================
# MAIN EXECUTION
# ==========================================

def main():

    try:

        validate_databricks_config()

        # 1. List jobs
        list_databricks_jobs()

        # 2. Get job details
        get_databricks_job_details(JOB_ID)

        # 3. List latest five runs
        list_databricks_job_runs(JOB_ID, limit=5)

        # 4. Check latest run
        latest_run = get_latest_job_status(JOB_ID)

        # 5. Get complete latest run details
        if latest_run:

            run_id = latest_run.get("run_id")

            if run_id:
                get_databricks_run_details(run_id)

        print("\n===== DAY 17 MONITORING COMPLETED =====")

    except Exception as error:

        print("\nDatabricks monitoring failed!")
        print("Error:", error)


if __name__ == "__main__":
    main()
