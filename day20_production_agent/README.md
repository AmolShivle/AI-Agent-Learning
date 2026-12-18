# Day 20 – Production-Ready Multi-Agent AI System

## Project Overview

This project demonstrates a production-oriented Multi-Agent AI Assistant for Data Engineering operations using LangGraph, LangChain, OpenAI, and Databricks REST APIs.

The system coordinates specialized AI agents to retrieve Databricks jobs, inspect job execution history, and analyze execution failures.

## Architecture

**Main components:**

- **Supervisor:** Routes user queries to the appropriate specialist agent.
- **Jobs Agent:** Lists Databricks jobs and retrieves job details.
- **Runs Agent:** Retrieves and examines job execution history.
- **Analysis Agent:** Analyzes execution results and identifies possible failure causes.
- **Shared State:** Maintains workflow information, messages, agent history, results, and errors.
- **Persistent Memory:** Uses SQLite checkpointing through LangGraph.
- **Observability:** Records workflow events, agent execution times, and errors in JSONL logs.
- **Retry Handler:** Handles temporary API failures using retry and exponential backoff.
- **Testing:** Validates state management, retry behavior, observability, and agent workflows.

## Technology Stack

- Python 3.12
- LangChain
- LangGraph
- LangGraph SQLite Checkpointer
- LangChain OpenAI
- OpenAI API
- Databricks REST API
- SQLite
- Requests
- Python Logging
- Pytest / Python unittest.mock

## Project Structure

```text
day20_production_agent/
│
├── agents/
├── tools/
│   └── databricks_tools.py
├── data/
├── logs/
├── tests/
│   ├── __init__.py
│   ├── test_workflow.py
│   └── test_retry_errors.py
│
├── agents_factory.py
├── config.py
├── main.py
├── memory.py
├── observability.py
├── retry_handler.py
├── state.py
├── supervisor.py
├── workflow.py
├── test_observability.py
├── test_retry.py
├── test_state.py
├── .env.example
└── README.md
```

## Key Features

### 1. Multi-Agent Coordination
A supervisor dynamically routes user requests to specialist agents.

### 2. Databricks Integration
Uses Databricks REST APIs to:
- List jobs.
- Retrieve job details.
- Retrieve recent job runs.
- Inspect execution status.

### 3. Persistent Memory
SQLite checkpointing maintains workflow state across invocations using thread IDs.

### 4. Observability
Structured JSONL logs capture:
- Workflow execution.
- Agent execution.
- Execution duration.
- Errors and exceptions.

### 5. Error Recovery
Implements retry logic for:
- HTTP 429 rate-limit errors.
- HTTP 5xx server errors.
- Temporary network failures.

Permanent errors such as HTTP 401 and 403 are not retried.

### 6. Human-in-the-Loop
Databricks job execution is separated from the normal read-only workflow and requires explicit human approval.

## Configuration

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key
DATABRICKS_HOST=https://your-databricks-workspace
DATABRICKS_TOKEN=your_databricks_token
```

Never commit `.env` or real credentials to GitHub.

## Run the Application

Activate your virtual environment and navigate to the project folder.

```powershell
python main.py
```

Example queries:

```text
List all Databricks jobs

Show the latest runs of job ID 419067038790481

Analyse the latest execution failures of job ID 419067038790481
```

## Run Tests

```powershell
python test_state.py
python test_retry.py
python test_observability.py
python tests/test_retry_errors.py
```

## Learning Outcomes

By completing this project, the following production-oriented AI Agent concepts were implemented:

- Multi-agent architecture.
- Supervisor-based routing.
- LangGraph shared state.
- Persistent checkpointing.
- Agent coordination.
- Structured logging and observability.
- Retry mechanisms and exponential backoff.
- API error handling.
- Human-in-the-loop approval.
- Integration and reliability testing.

## Future Enhancements

- LangSmith tracing and monitoring.
- PostgreSQL-based persistent checkpointing.
- Role-based access control.
- Deployment using FastAPI and Docker.
- CI/CD automation.
- Production monitoring and alerting.

---

**Project:** AI Agent Development Journey – Day 20  
**Focus:** Production-Ready Multi-Agent AI System for Data Engineering
