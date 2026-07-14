import uuid
from backend.app.orchestrator.state import AgentState
from backend.app.orchestrator.tools.market_tools import get_financial_metrics

async def financial_node(state: AgentState) -> dict:
    """
    Financial Analyst agent: retrieves balance sheets, income statements,
    and cash flows, calculating growth margins and return metrics.
    """
    ticker = state.get("ticker", "DEMO")
    print(f"\n--- [Node: Financial Analysis] Gathering financial statements for {ticker} ---")
    
    # 1. Fetch data from Yahoo Finance / Mock Fallback
    metrics = get_financial_metrics(ticker)
    
    # 2. Perform baseline calculations for evaluation
    # Let's compute a simple quantitative score from 0 to 10
    score = 0.0
    
    # Add points for ROIC/ROE (High Return on Capital indicates competitive moat)
    roic = metrics.get("roic", 0.0)
    if roic >= 0.20:
        score += 3.0
    elif roic >= 0.12:
        score += 2.0
    elif roic >= 0.05:
        score += 1.0
        
    # Add points for Growth
    rev_growth = metrics.get("revenue_growth_3yr_avg", 0.0)
    if rev_growth >= 0.25:
        score += 3.0
    elif rev_growth >= 0.15:
        score += 2.0
    elif rev_growth >= 0.08:
        score += 1.0
        
    # Add points for Balance Sheet Strength (low debt)
    debt_equity = metrics.get("debt_to_equity", 0.0)
    if debt_equity <= 0.30:
        score += 2.0
    elif debt_equity <= 1.0:
        score += 1.0
        
    # Add points for positive Cash Flow
    fcf = metrics.get("free_cash_flow", 0)
    if fcf > 10000000:
        score += 2.0
    elif fcf > 0:
        score += 1.0
        
    metrics["computed_quantitative_score"] = round(score, 1)

    log_entry = {
        "id": str(uuid.uuid4()),
        "stage": "Financial Analysis",
        "action": "COMPLETED",
        "reviewer": "Financial Analyst Node",
        "feedback": f"Computed quant score: {metrics['computed_quantitative_score']}/10. (ROIC={roic:.1%}, FCF={fcf/1e6:.1f}M, D/E={debt_equity:.2f})",
        "created_at": None
    }

    return {
        "current_stage": "Financial Analysis",
        "financial_data": metrics,
        "audit_logs": [log_entry]
    }
