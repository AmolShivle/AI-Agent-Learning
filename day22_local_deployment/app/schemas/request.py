from pydantic import BaseModel, Field


class AgentRequest(BaseModel):

    user_query: str = Field(
        ...,
        min_length=3,
        max_length=1000,
        description="Question or instruction for the AI agent"
    )