
import sys
from pathlib import Path
from unittest.mock import Mock, patch

import requests

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from tools.databricks_tools import databricks_api_get


@patch("tools.databricks_tools.requests.get")
def test_authentication_error_not_retried(mock_get):

    response = Mock()
    response.status_code = 401
    response.text = "Unauthorized"

    response.raise_for_status.side_effect = requests.HTTPError(
        "401 Unauthorized",
        response=response
    )

    mock_get.return_value = response

    try:
        # Call the function directly. Do not use .invoke()
        databricks_api_get("/api/2.2/jobs/list")

    except RuntimeError as error:
        print("Authentication error handled:", error)

    assert mock_get.call_count == 1

    print("401 error was not retried!")
    print("Permanent error test passed!")



@patch("tools.databricks_tools.time.sleep")
@patch("tools.databricks_tools.requests.get")
def test_server_error_is_retried(mock_get, mock_sleep):

    failed_response = Mock()
    failed_response.status_code = 503

    failed_response.raise_for_status.side_effect = requests.HTTPError(
        "503 Service Unavailable",
        response=failed_response
    )

    success_response = Mock()
    success_response.status_code = 200
    success_response.json.return_value = {
        "jobs": [{"job_id": 123, "settings": {"name": "TestJob"}}]
    }
    success_response.raise_for_status.return_value = None

    mock_get.side_effect = [
        failed_response,
        failed_response,
        success_response
    ]

    result = databricks_api_get("/api/2.2/jobs/list")

    assert mock_get.call_count == 3
    assert result["jobs"][0]["job_id"] == 123

    print("HTTP 503 retry test passed!")
    print("Total API attempts:", mock_get.call_count)


if __name__ == "__main__":
    test_authentication_error_not_retried()
    test_server_error_is_retried()