from typing import TypedDict, List, Dict, Any, Annotated

def append_reducer(left: List[Any], right: List[Any]) -> List[Any]:
    """Helper reducer to append new items to lists in state."""
    left = left or []
    right = right or []
    return left + right

def merge_reducer(left: Dict[str, Any], right: Dict[str, Any]) -> Dict[str, Any]:
    """Helper reducer to merge updates into dictionaries."""
    left = left or {}
    right = right or {}
    return {**left, **right}

def blockers_reducer(left: List[str], right: List[str]) -> List[str]:
    """Helper reducer to merge unique blockers, allowing reset using 'CLEAR_ALL'."""
    left = left or []
    right = right or []
    if "CLEAR_ALL" in right:
        return [r for r in right if r != "CLEAR_ALL"]
    merged = list(left)
    for r in right:
        if r not in merged:
            merged.append(r)
    return merged

class AgentState(TypedDict):
    # Inputs & Metadata
    project_name: str
    run_id: str
    
    # State tracking
    current_stage: str  # CWD_REVIEW, PLANNING, DEVELOPING, TESTING, DEPLOYING, COMPLETE
    status: str  # PLANNING, DEVELOPING, TESTING, WAITING_FOR_CLIENT, DEPLOYED, FAILED
    
    # Project Specifications (PRD, Architecture, Designs)
    specs: Annotated[Dict[str, Any], merge_reducer]
    
    # Codebase files (frontend, backend, database scripts)
    codebase: Annotated[Dict[str, Any], merge_reducer]
    
    # API / Database interfaces and contracts (enables direct dev coordination)
    contracts: Annotated[Dict[str, Any], merge_reducer]
    
    # QA & Security review outcomes
    test_results: Annotated[Dict[str, Any], merge_reducer]
    
    # Active blockers reported by agents
    blockers: Annotated[List[str], blockers_reducer]
    
    # Target Deployment URL
    deployment_url: str
    
    # Inter-agent communication messages
    messages: Annotated[List[Dict[str, Any]], append_reducer]
    
    # CWD decision tracking & logging
    audit_logs: Annotated[List[Dict[str, Any]], append_reducer]
    revision_count: int
    
    # Human client feedback gate
    client_approved: bool
    client_feedback: str
