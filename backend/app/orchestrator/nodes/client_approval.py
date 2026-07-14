import uuid
from backend.app.orchestrator.state import AgentState

async def client_approval_node(state: AgentState) -> dict:
    """
    Client Approval Gate Node:
    Runs after execution resumes from human interrupt. Processes client decisions.
    """
    project_name = state.get("project_name", "Demo Project")
    approved = state.get("client_approved", False)
    feedback = state.get("client_feedback", "No feedback provided")
    
    print(f"\n--- [Client Gate Node] Processing Client Approval for '{project_name}' ---")
    print(f"[Client] Approved: {approved} | Comment: {feedback}")
    
    action = "APPROVE" if approved else "VETO"
    log_entry = {
        "id": str(uuid.uuid4()),
        "agent": "Client",
        "action": action,
        "content": f"Client feedback received. Decision: {action}. Comment: {feedback}"
    }
    
    return {
        "audit_logs": [log_entry]
    }
