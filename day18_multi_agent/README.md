# Day 18: Multi-Agent Data Engineering Assistant

## Project Overview

A multi-agent Data Engineering Assistant built using
LangChain, LangGraph, OpenAI and SQLite.

The application uses a Supervisor Agent to select
specialist agents based on the user's request.

## Architecture

1. Shared State using TypedDict
2. Data Analysis Agent
3. Pipeline Monitoring Agent
4. Root Cause Analysis Agent
5. Data Quality Agent
6. Supervisor Agent
7. Conditional Routing using LangGraph
8. SQLite Persistent Checkpointing
9. Error Handling and Logging

## Technology Stack

- Python
- LangChain
- LangChain OpenAI
- LangGraph
- SQLite
- TypedDict
- python-dotenv

## Project Structure

```text
day18_multi_agent/
├── main.py
├── state.py
├── config.py
├── agents.py
├── supervisor.py
├── workflow.py
├── test_state.py
├── test_agents.py
├── test_supervisor.py
├── test_workflow.py
└── README.md
```

## Setup

Activate the project virtual environment.

Install dependencies:

```bash
pip install langchain langchain-openai langgraph langgraph-checkpoint-sqlite pydantic python-dotenv
```

Create a `.env` file in the project root:

```text
OPENAI_API_KEY=your_openai_api_key
```

Never commit your actual API key.

## Run the Application

From the `day18_multi_agent` directory:

```bash
python main.py
```

## Run Tests

```bash
python test_state.py
python test_agents.py
python test_supervisor.py
python test_workflow.py
```

## Key Learning Outcomes

- Building specialist AI agents
- Designing a Supervisor Agent
- Sharing state between agents
- Conditional routing with LangGraph
- Building cyclic agent workflows
- Persistent checkpointing with SQLite
- Error handling and execution logging

## Future Enhancements

- Integrate live Databricks REST APIs.
- Add tools for pipeline monitoring.
- Add Human-in-the-Loop approval.
- Add automated data quality checks.
- Add workflow evaluation and observability.
