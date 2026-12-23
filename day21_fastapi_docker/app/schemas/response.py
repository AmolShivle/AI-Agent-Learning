from pydantic import BaseModel
from typing import List


class AgentResponse(BaseModel):

    query: str
    response: str
    workflow_status: str
    agent_history: List[str]
    errors: List[str]