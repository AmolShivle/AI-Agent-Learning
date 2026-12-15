from typing import TypedDict, Optional, List, Dict, Any


# --------------------------------------------------
# DAY 18: SHARED MULTI-AGENT STATE
# --------------------------------------------------

class DataEngineeringState(TypedDict, total=False):

    # Original user request
    user_query: str

    # Supervisor decision
    next_agent: str

    # Data Analysis Agent output
    data_analysis_result: str

    # Pipeline Agent output
    pipeline_analysis_result: str

    # Root Cause Agent output
    root_cause_result: str

    # Data Quality Agent output
    quality_result: str

    # Combined findings
    agent_findings: List[str]

    # Final supervisor response
    final_report: str

    # Error information
    errors: List[str]

    # Workflow execution status
    status: str

    # Additional metadata
    metadata: Dict[str, Any]

    # Number of specialist agents executed
    routing_count: int