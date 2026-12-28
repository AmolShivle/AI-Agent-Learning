from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(
    title="AI Agent API",
    description="REST API for Day 20 LangGraph Multi-Agent System",
    version="1.0.0"
)

app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "Welcome to AI Agent API!",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AI Agent API"
    }
