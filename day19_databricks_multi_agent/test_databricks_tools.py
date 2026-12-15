from databricks_tools import (
    list_databricks_jobs,
    get_databricks_job,
    list_databricks_job_runs
)


def main():

    print("\n===== DAY 19: DATABRICKS TOOL TEST =====")

    print("\n1. Listing Databricks jobs...")

    jobs = list_databricks_jobs.invoke({
        "limit": 10
    })

    print(jobs)

    job_id = 419067038790481

    print("\n2. Fetching job details...")

    job = get_databricks_job.invoke({
        "job_id": job_id
    })

    print(job)

    print("\n3. Fetching recent job runs...")

    runs = list_databricks_job_runs.invoke({
        "job_id": job_id,
        "limit": 5
    })

    print(runs)


if __name__ == "__main__":
    main()
