from fastapi import APIRouter, HTTPException

from app.services.agent_service import execute_agent
from app.schemas.request import AgentRequest
from app.schemas.response import AgentResponse

router = APIRouter()


@router.get("/agent/health")
def agent_health():
    return {
        "status": "healthy",
        "service": "LangGraph AI Agent"
    }


@router.post("/agent/run", response_model=AgentResponse)
def run_agent(request: AgentRequest):

    try:
        result = execute_agent(request.user_query)
        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
