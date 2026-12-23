# Day 21 – Deploy Multi-Agent AI System Using FastAPI and Docker

## Project Overview

This project demonstrates how to deploy a LangGraph-based Multi-Agent AI System as a REST API using **FastAPI** and **Docker**.

It integrates the production-ready multi-agent workflow developed in Day 20 with FastAPI, allowing users to interact with AI agents through HTTP requests.

The system connects to Databricks APIs to retrieve job information and job run details.

## Architecture

```text
             User / API Client
                    |
                    v
             FastAPI Application
                    |
                    v
              API Endpoint
             POST /agent/run
                    |
                    v
              Agent Service
                    |
                    v
          Day 20 LangGraph Workflow
                    |
                    v
             Supervisor Agent
                    |
             +------+------+
             |             |
             v             v
         Jobs Agent     Runs Agent
             |             |
             +------+------+
                    |
                    v
             Databricks REST API
                    |
                    v
              JSON Response
```

## Technologies Used

- Python 3.12
- FastAPI
- Uvicorn
- Pydantic
- LangChain
- LangGraph
- OpenAI API
- Databricks REST API
- Docker

## Project Structure

```text
day21_fastapi_docker/
│
├── README.md
├── requirements.txt
├── Dockerfile
├── .dockerignore
│
└── app/
    ├── __init__.py
    ├── main.py
    │
    ├── api/
    │   ├── __init__.py
    │   └── routes.py
    │
    ├── schemas/
    │   ├── __init__.py
    │   ├── request.py
    │   └── response.py
    │
    └── services/
        ├── __init__.py
        └── agent_service.py
```

The Day 21 application integrates with the existing `day20_production_agent` project located in the repository root.

## Features

- REST API using FastAPI.
- Request validation using Pydantic.
- Integration with the Day 20 LangGraph multi-agent workflow.
- Supervisor-based agent routing.
- Databricks job and job-run information retrieval.
- Structured JSON API responses.
- API documentation using Swagger UI.
- Docker image creation and container deployment.
- Environment-based configuration for API credentials.

## Prerequisites

Install the following:

- Python 3.12+
- Docker Desktop
- Git
- OpenAI API key
- Databricks workspace and API token

## 1. Install Dependencies

Activate the project's virtual environment and install dependencies:

```powershell
uv pip install -r day21_fastapi_docker/requirements.txt
```

## 2. Configure Environment Variables

Create a `.env.docker` file inside the `day21_fastapi_docker` directory.

Add the following configuration:

```env
OPENAI_API_KEY=your_openai_api_key
DATABRICKS_HOST=https://your-databricks-workspace
DATABRICKS_TOKEN=your_databricks_token
```

**Security:** Never commit `.env.docker` or expose API credentials in GitHub.

## 3. Run FastAPI Locally

From the repository root:

```powershell
uvicorn app.main:app --reload
```

Alternatively, navigate to the Day 21 directory and run:

```powershell
cd day21_fastapi_docker
uvicorn app.main:app --reload
```

Open Swagger UI:

http://127.0.0.1:8000/docs

## 4. Build Docker Image

Run this command from the repository root:

```powershell
docker build -f day21_fastapi_docker/Dockerfile -t ai-agent-api:day21 .
```

Verify the image:

```powershell
docker images
```

## 5. Run Docker Container

```powershell
docker run -d --name ai-agent-container -p 8000:8000 --env-file day21_fastapi_docker/.env.docker ai-agent-api:day21
```

Verify the running container:

```powershell
docker ps
```

View container logs:

```powershell
docker logs ai-agent-container
```

Stop the container:

```powershell
docker stop ai-agent-container
```

Remove the container when no longer needed:

```powershell
docker rm ai-agent-container
```

## 6. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Application health check |
| GET | `/agent/health` | Agent service health check |
| POST | `/agent/run` | Execute the LangGraph workflow |

## 7. Test the AI Agent API

Open Swagger UI:

http://localhost:8000/docs

Select `POST /agent/run` and use the following request:

**Example 1: List Databricks Jobs**

```json
{
  "user_query": "List all Databricks jobs"
}
```

**Example 2: Get Latest Job Run Details**

```json
{
  "user_query": "job id = 419067038790481 share the latest run detail"
}
```

### Sample API Response

```json
{
  "query": "job id = 419067038790481 share the latest run detail",
  "response": "Latest run details retrieved successfully.",
  "workflow_status": "COMPLETED",
  "agent_history": [
    "supervisor",
    "runs_agent"
  ],
  "errors": []
}
```

The response text above is illustrative. Actual job and run details are returned by the Databricks API.

## 8. Response Fields

| Field | Description |
|---|---|
| query | Original user query |
| response | AI agent's response |
| workflow_status | Workflow execution status |
| agent_history | Sequence of agents executed |
| errors | Errors encountered during execution |

## 9. Learning Outcomes

Through this project, I learned:

1. How to expose an AI Agent workflow through REST APIs.
2. How to build API endpoints using FastAPI.
3. How to validate requests and responses using Pydantic.
4. How to integrate LangGraph workflows with FastAPI.
5. How to package Python applications using Docker.
6. How to build and run Docker containers.
7. How to configure environment variables securely.
8. How to test deployed AI Agent APIs using Swagger UI.
9. How to integrate a multi-agent application with Databricks.

## 10. Future Enhancements

- Deploy the Dockerized API to Azure or Google Cloud.
- Add authentication and API authorization.
- Implement API rate limiting.
- Add automated unit and integration tests.
- Introduce CI/CD using GitHub Actions.
- Add production monitoring and centralized logging.

## Author

**AI Agent / GenAI Engineering Learning Journey – Day 21**

GitHub Repository:  
https://github.com/AmolShivle/AI-Agent-Learning
