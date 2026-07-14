import uuid
from backend.app.orchestrator.state import AgentState
from backend.app.orchestrator.nodes.utils import call_llm_json
from backend.app.vector_db import search_company_knowledge

async def qualitative_node(state: AgentState) -> dict:
    """
    Qualitative Analyst agent: searches indexed snippets in Qdrant,
    formulates a profile of business moat, market trends, and competitive risks via LLM.
    """
    ticker = state.get("ticker", "DEMO").upper()
    print(f"\n--- [Node: Qualitative Analysis] Synthesizing qualitative findings for {ticker} ---")
    
    # 1. Fetch relevant research chunks from Qdrant
    rag_context = ""
    try:
        results = search_company_knowledge(ticker, query="competitive advantage product market fit risks")
        if results:
            rag_context = "\n".join([f"- {r['text']}" for r in results])
            print(f"[Qualitative] Retrieved {len(results)} chunks from Qdrant vector memory.")
    except Exception as e:
        print(f"[Qualitative] Warning: Qdrant vector search failed/skipped: {e}")

    if not rag_context:
        rag_context = "No specific vector context available."

    # 2. Formulate prompts for the LLM
    system_prompt = (
        "You are an expert equity research analyst specializing in finding multi-bagger compounders. "
        "Your task is to evaluate the company's qualitative traits based on vector research. "
        "Format your answer as a JSON object with keys: "
        "'moat_strength' (High, Medium, Low), 'moat_description', "
        "'industry_tailwind' (Strong, Neutral, Weak), 'industry_description', "
        "'operational_risks', 'qualitative_score' (float 0.0 to 10.0)."
    )
    
    user_prompt = (
        f"Analyze company {ticker} using the following web context: \n\n"
        f"{rag_context}\n\n"
        "Assess their product strength, pricing power, industry tailwinds, and risks. "
        "Remember to reply ONLY with the JSON object."
    )

    # 3. Create mock fallback data depending on the ticker type
    if ticker == "TRASH":
        mock_fallback = {
            "moat_strength": "Low",
            "moat_description": "Commoditised garbage collection business with high capital intensity and zero pricing power.",
            "industry_tailwind": "Weak",
            "industry_description": "Highly regulated industry undergoing margin contraction and pricing caps.",
            "operational_risks": "Extreme debt burden, regulatory fines, and loss of municipal service contracts.",
            "qualitative_score": 2.0
        }
    elif ticker == "VETO_REDO":
        mock_fallback = {
            "moat_strength": "Medium",
            "moat_description": "Strong customer lock-in for enterprise software, but unit economics are currently negative.",
            "industry_tailwind": "Strong",
            "industry_description": "Rapid adoption of cloud automation tools, but heavy entry of well-funded competitors.",
            "operational_risks": "High customer churn if product development slows; reliance on external financing.",
            "qualitative_score": 6.0
        }
    else:
        # Standard candidate (e.g., solid compounder)
        mock_fallback = {
            "moat_strength": "High",
            "moat_description": "Proprietary software platform with massive switching costs and strong developer network effects.",
            "industry_tailwind": "Strong",
            "industry_description": "Exponential growth in digital transformation and enterprise AI workflows.",
            "operational_risks": "Talent retention costs and potential execution delays in international markets.",
            "qualitative_score": 8.5
        }

    # 4. Invoke LLM (with auto-fallback if no API keys)
    response_json = await call_llm_json(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        mock_fallback_data=mock_fallback
    )

    # Merge results
    qual_score = response_json.get("qualitative_score", 5.0)
    
    log_entry = {
        "id": str(uuid.uuid4()),
        "stage": "Qualitative Analysis",
        "action": "COMPLETED",
        "reviewer": "Qualitative Analyst Node",
        "feedback": f"Completed qualitative assessment. Moat: {response_json.get('moat_strength')}. Score: {qual_score}/10.",
        "created_at": None
    }

    return {
        "current_stage": "Qualitative Analysis",
        "qualitative_data": response_json,
        "audit_logs": [log_entry]
    }
