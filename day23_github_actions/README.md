# Day 23 – CI/CD Pipeline for AI Agent using GitHub Actions

[![AI Agent CI Pipeline](https://github.com/AmolShivle/AI-Agent-Learning/actions/workflows/ci.yml/badge.svg)](https://github.com/AmolShivle/AI-Agent-Learning/actions/workflows/ci.yml)

## 1. Overview

This project implements a Continuous Integration (CI) pipeline for an AI Agent application using GitHub Actions.

The pipeline automatically validates Python code, executes unit tests, and builds a Docker image whenever code changes are pushed to GitHub.

**Learning objectives:**
- Understand CI/CD fundamentals.
- Automate Python testing with GitHub Actions.
- Validate Python syntax.
- Automate Docker image builds.
- Configure GitHub repository secrets.
- Implement production-style workflow improvements.
- Apply CI/CD security best practices.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Application development |
| pytest | Unit testing |
| Git & GitHub | Version control |
| GitHub Actions | CI automation |
| Docker | Container image validation |
| FastAPI | AI Agent API |
| LangGraph | Multi-agent workflow |

## 3. CI/CD Architecture


![alt text](image.png)



Developer → GitHub Repository → GitHub Actions

1. A developer pushes changes to the `main` branch or creates a pull request.
2. GitHub Actions starts the CI workflow.
3. Python CI Checks install dependencies, verify syntax, and run unit tests.
4. Docker Build Validation runs after Python checks succeed.
5. The workflow reports success or failure.

## 4. Workflow Configuration

Workflow file:

`.github/workflows/ci.yml`

**Triggers:**
- Push to `main`
- Pull requests targeting `main`
- Manual execution using `workflow_dispatch`

### Job 1 – Python CI Checks

- Checkout repository.
- Set up Python 3.12.
- Cache pip dependencies.
- Install project dependencies.
- Verify Python version.
- Verify GitHub secrets when applicable.
- Compile Python application files.
- Execute Day20 unit tests.

### Job 2 – Docker Build Validation

- Checkout repository.
- Build the Day22 Docker image.
- Run only after the Python CI job succeeds.

Docker build command:

```powershell
docker build -f day22_local_deployment/Dockerfile -t ai-agent-api:ci .
```

## 5. Production-style Improvements

| Improvement | Implementation |
|---|---|
| Separate jobs | Python checks and Docker build |
| Job dependency | `needs: python-check` |
| Dependency caching | `cache: pip` |
| Concurrency control | Cancel outdated workflow runs |
| Timeout protection | 10 minutes per job |
| Least privilege | `contents: read` |

## 6. GitHub Secrets and Security

The following repository secrets are configured in GitHub:

- `OPENAI_API_KEY`
- `DATABRICKS_HOST`
- `DATABRICKS_TOKEN`

Security practices:
- Credentials are stored in GitHub Secrets.
- Real credentials are never committed to Git.
- Unit tests use dummy environment variables.
- Secret verification checks that required values are configured without printing them.
- Pull requests do not receive the real secrets verification step.
- GitHub Actions uses read-only repository permissions.

## 7. Local Validation

Python unit tests:

```powershell
python -m pytest -q day20_production_agent/test_state.py day20_production_agent/tests/test_retry_errors.py
```

Python syntax validation:

```powershell
python -m compileall -q day22_local_deployment/app
```

Docker build validation:

```powershell
docker build -f day22_local_deployment/Dockerfile -t ai-agent-api:ci .
```

## 8. Expected Results

- Python syntax validation succeeds.
- All four selected Day20 unit tests pass.
- Docker image builds successfully.
- Docker build starts only after Python checks succeed.
- GitHub Actions reports the workflow result.

## 9. Important Scope

This project implements CI and Docker build validation.

It does not automatically push images to Docker Hub or deploy to a cloud platform. Deployment automation can be added as a future learning exercise.

## 10. Skills Demonstrated

- GitHub Actions workflow development.
- Python test automation.
- Docker build automation.
- CI pipeline design.
- Dependency caching.
- Job orchestration.
- GitHub Secrets management.
- Least-privilege security.
- CI troubleshooting.

**Project:** AI Agent Learning Journey – Day 23  
**Repository:** https://github.com/AmolShivle/AI-Agent-Learning