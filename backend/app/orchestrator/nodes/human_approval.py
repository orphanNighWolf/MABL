import uuid
from backend.app.orchestrator.state import AgentState

async def human_approval_node(state: AgentState) -> dict:
    """
    Human Approval Node: Executed after execution resumes from interrupt.
    Processes the decision (approval/rejection) made by the human gatekeeper.
    """
    ticker = state.get("ticker", "DEMO").upper()
    approved = state.get("human_approved", False)
    feedback = state.get("human_feedback", "No feedback provided")
    
    print(f"\n--- [Node: Human Approval Gate] Processing decision for {ticker} ---")
    print(f"[Human Gate] Approved: {approved}, Feedback: {feedback}")
    
    if approved:
        action = "APPROVE"
        status = "APPROVED"
        log_feedback = f"Human gatekeeper approved this company analysis. Comment: {feedback}"
    else:
        action = "REJECT"
        status = "REJECTED"
        log_feedback = f"Human gatekeeper rejected this company analysis. Comment: {feedback}"

    log_entry = {
        "id": str(uuid.uuid4()),
        "stage": "Human Approval",
        "action": action,
        "reviewer": "Human Gatekeeper",
        "feedback": log_feedback,
        "created_at": None
    }

    return {
        "status": status,
        "audit_logs": [log_entry]
    }
