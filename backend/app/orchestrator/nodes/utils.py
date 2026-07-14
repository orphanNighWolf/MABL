import json
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import SystemMessage, HumanMessage
from backend.app.config import settings

def get_llm():
    """Instantiates the ChatModel according to settings."""
    if settings.LLM_PROVIDER == "anthropic":
        key = settings.ANTHROPIC_API_KEY
        if not key or "your-anthropic" in key:
            return None
        return ChatAnthropic(
            model=settings.MODEL_NAME or "claude-3-5-sonnet-20240620",
            anthropic_api_key=key,
            temperature=0.2
        )
    else:
        key = settings.OPENAI_API_KEY
        if not key or "your-openai" in key:
            return None
        return ChatOpenAI(
            model=settings.MODEL_NAME or "gpt-4o",
            api_key=key,
            temperature=0.2
        )

async def call_llm_json(system_prompt: str, user_prompt: str, mock_fallback_data: dict) -> dict:
    """
    Calls the configured LLM and returns the parsed JSON response.
    Falls back to mock_fallback_data if API keys are missing or the API call fails.
    """
    llm = get_llm()
    if llm is None:
        # Key missing, return mock fallback
        print("[LLM Wrapper] API key is missing. Using mock fallback data.")
        return mock_fallback_data

    try:
        messages = [
            SystemMessage(content=system_prompt + "\nIMPORTANT: You must return ONLY a valid raw JSON object. Do not include markdown formatting or backticks."),
            HumanMessage(content=user_prompt)
        ]
        
        response = await llm.ainvoke(messages)
        content = response.content.strip()
        
        # Clean markdown code blocks if any
        if content.startswith("```json"):
            content = content.replace("```json", "", 1)
        if content.endswith("```"):
            content = content.rsplit("```", 1)[0]
        content = content.strip()
        
        return json.loads(content)
    except Exception as e:
        print(f"[LLM Wrapper] Error invoking LLM: {e}. Falling back to mock data.")
        return mock_fallback_data
