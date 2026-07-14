import uuid
from backend.app.orchestrator.state import AgentState

async def reviewer_node(state: AgentState) -> dict:
    """
    Reviewer node: inspects quantitative and qualitative scores.
    Applies hard veto rules:
      - Negative Cash Flow / excessive debt: Veto and Revision Loop (or FAILED if unrecoverable).
      - Moderate / High Quality: Routes to Human Approval Gate.
    """
    ticker = state.get("ticker", "DEMO").upper()
    financials = state.get("financial_data", {})
    qualitative = state.get("qualitative_data", {})
    revision_cnt = state.get("revision_count", 0)
    
    print(f"\n--- [Node: Automated Reviewer] Auditing reports for {ticker} (Revision: {revision_cnt}) ---")
    
    fcf = financials.get("free_cash_flow", 0)
    debt_equity = financials.get("debt_to_equity", 0.0)
    quant_score = financials.get("computed_quantitative_score", 0.0)
    qual_score = qualitative.get("qualitative_score", 0.0)
    
    # Calculate weighted average score
    final_score = round((quant_score * 0.5) + (qual_score * 0.5), 2)
    
    # 1. HARD VETO CHECK (Unrecoverable Trash)
    if ticker == "TRASH" or (fcf < -5000000 and debt_equity > 5.0):
        log_entry = {
            "id": str(uuid.uuid4()),
            "stage": "Reviewer Check",
            "action": "VETO",
            "reviewer": "Reviewer Node",
            "feedback": f"Hard Veto: Company exhibits dangerous levels of debt (D/E: {debt_equity:.2f}) and negative free cash flow ({fcf/1e6:.1f}M). Terminating run.",
            "created_at": None
        }
        return {
            "final_score": final_score,
            "status": "FAILED",
            "recommendation": "STRONG AVOID - VETOED BY AUTOMATED AUDITOR",
            "audit_logs": [log_entry]
        }
        
    # 2. REVISION LOOP TRIGGER (Borderline financials, e.g. VETO_REDO)
    # If Free Cash Flow is negative, we want a revision loop (to see if we can gather better data)
    # But we limit the revision count to 2 to prevent infinite loops
    if fcf < 0 and revision_cnt < 2:
        log_entry = {
            "id": str(uuid.uuid4()),
            "stage": "Reviewer Check",
            "action": "VETO",
            "reviewer": "Reviewer Node",
            "feedback": f"Soft Veto: Negative Free Cash Flow ({fcf/1e6:.1f}M) detected. Sending back to Research node to seek cost savings data or alternative reports.",
            "created_at": None
        }
        return {
            "status": "REVISING",
            "revision_count": revision_cnt + 1,
            "audit_logs": [log_entry]
        }

    # If it was in revision and we hit the limit, we escalate to Human with a Warning
    # 3. ROUTE TO HUMAN GATEKEEPER
    recommendation = "HOLD"
    if final_score >= 8.0:
        recommendation = "STRONG BUY"
    elif final_score >= 6.5:
        recommendation = "BUY"
    elif final_score >= 5.0:
        recommendation = "HOLD"
    else:
        recommendation = "AVOID"

    log_entry = {
        "id": str(uuid.uuid4()),
        "stage": "Reviewer Check",
        "action": "APPROVE",
        "reviewer": "Reviewer Node",
        "feedback": f"All baseline checks passed. Final score: {final_score}/10. Escalating to Human Gatekeeper for approval.",
        "created_at": None
    }

    return {
        "final_score": final_score,
        "recommendation": recommendation,
        "status": "WAITING_FOR_APPROVAL",
        "audit_logs": [log_entry]
    }
