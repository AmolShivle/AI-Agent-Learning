# Day 19 – Databricks Multi-Agent AI Assistant

## Project Overview
A multi-agent AI assistant built using Python, LangChain, LangGraph, and Databricks REST APIs.

The assistant understands natural-language requests and routes them to specialized agents.

## Features
- List Databricks jobs.
- Retrieve Databricks job details.
- View recent job runs.
- Supervisor-based agent routing.
- Human-in-the-loop approval before job execution.
- Retry handling for transient API failures.
- Logging and error handling.
- LangGraph workflow orchestration.

## Project Structure

```text
day19_databricks_multi_agent/
│
├── main.py
├── config.py
├── state.py
├── databricks_tools.py
├── agents.py
├── supervisor.py
├── workflow.py
├── approval_workflow.py
├── test_databricks_tools.py
├── test_agents.py
├── test_workflow.py
└── README.md
```

## Technologies
- Python
- OpenAI
- LangChain
- LangGraph
- Databricks REST API
- SQLite
- Requests

## How to Run

1. Activate your virtual environment.
2. Configure the required environment variables in `.env`.
3. Install the required dependencies.
4. Navigate to this project directory.
5. Run:

```bash
python main.py
```

## Example Questions

- List all available Databricks jobs.
- Get details of job ID 419067038790481.
- Show me the latest 5 runs for job ID 419067038790481.

## Human-in-the-Loop

The separate `approval_workflow.py` demonstrates human approval before triggering a Databricks job run.

## Learning Outcomes

- Multi-agent architecture.
- Supervisor-based routing.
- Tool calling and API integration.
- LangGraph state management.
- Human-in-the-loop execution.
- Retry mechanisms and logging.
- Error handling in AI agents.
