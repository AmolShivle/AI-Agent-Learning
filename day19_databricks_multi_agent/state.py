from typing import TypedDict, Optional, List


class DataEngineeringState(TypedDict, total=False):

    user_query: str

    next_agent: str

    agent_result: str

    errors: List[str]

    status: str
