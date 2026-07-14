import uuid
import re
from datetime import datetime
from typing import Dict, Any, List
from sqlmodel import select
from backend.app.db import async_session_maker, ProjectMemory

# Pattern checking for common secret forms (e.g. AWS keys, tokens, auth passwords, private keys, JWTs)
SECRET_PATTERNS = [
    re.compile(r"(?:api_key|apikey|secret|password|passwd|token|jwt|credential|private_key|auth_key)\s*[:=]\s*['\"a-zA-Z0-9_\-\.\/]+", re.IGNORECASE),
    re.compile(r"bearer\s+[a-zA-Z0-9_\-\.\/]+", re.IGNORECASE),
    re.compile(r"---BEGIN [A-Z ]+ PRIVATE KEY---", re.IGNORECASE)
]

def sanitize_and_validate_memory(content: str) -> None:
    """
    Enforces memory safety constraints. Rejects any content containing secrets, API keys, 
    credentials, tokens, or private keys.
    """
    for pattern in SECRET_PATTERNS:
        if pattern.search(content):
            print(f"[Memory] Blocked saving memory: detected sensitive credentials / secret patterns.")
            raise ValueError("Forbidden: Memory content contains sensitive credentials, API keys, or tokens.")

async def save_project_memory(
    memory_type: str,
    agent: str,
    content: str,
    run_id: uuid.UUID = None,
    metadata: Dict[str, Any] = None
) -> ProjectMemory:
    """
    Validates and persists a project memory to the relational database.
    """
    sanitize_and_validate_memory(content)
    
    async with async_session_maker() as session:
        new_memory = ProjectMemory(
            id=uuid.uuid4(),
            run_id=run_id,
            memory_type=memory_type,
            agent=agent,
            content=content,
            metadata_json=metadata or {}
        )
        session.add(new_memory)
        await session.commit()
        await session.refresh(new_memory)
        print(f"[Memory] Saved memory of type '{memory_type}' for agent '{agent}'.")
        return new_memory

async def retrieve_agent_memories(project_name: str, agent: str) -> List[ProjectMemory]:
    """
    Retrieves past memories related to a specific agent.
    """
    async with async_session_maker() as session:
        result = await session.execute(
            select(ProjectMemory)
            .where(ProjectMemory.agent == agent)
            .order_by(ProjectMemory.created_at.desc())
        )
        return result.scalars().all()

async def generate_agent_briefs(project_name: str) -> Dict[str, str]:
    """
    Retrieves past memories and compiles localized agent-specific briefings.
    """
    async with async_session_maker() as session:
        result = await session.execute(select(ProjectMemory))
        all_memories = result.scalars().all()
        
    briefs = {
        "Frontend": "Frontend Briefing: Standard responsive designs and dark-mode tokens.",
        "Backend": "Backend Briefing: JWT authentication and stateless routing rules.",
        "Database": "Database Briefing: Index rules and table structure guidelines.",
        "Security": "Security Briefing: Threat model checks and security compliance guidelines."
    }
    
    # Filter memories into briefs
    for mem in all_memories:
        m_type = mem.memory_type
        m_agent = mem.agent
        m_content = mem.content
        
        if m_agent in briefs:
            briefs[m_agent] += f"\n- [{m_type}] {m_content}"
        else:
            # If CWD or ALL memory, broadcast to relevant technical briefs
            if "SQL" in m_content or "Database" in m_content:
                briefs["Database"] += f"\n- [{m_type}] {m_content}"
            if "API" in m_content or "Auth" in m_content:
                briefs["Backend"] += f"\n- [{m_type}] {m_content}"
            if "Injection" in m_content or "Vulnerability" in m_content or "OWASP" in m_content:
                briefs["Security"] += f"\n- [{m_type}] {m_content}"
            if "CSS" in m_content or "Layout" in m_content or "Figma" in m_content:
                briefs["Frontend"] += f"\n- [{m_type}] {m_content}"
                
    return briefs

async def capture_retrospectives(run_id: uuid.UUID, project_name: str, status: str) -> List[ProjectMemory]:
    """
    At project close, CWD compiles short retrospective entries per agent:
    what went well, what recurred as a problem, what must change next time.
    """
    retros = []
    
    if status == "DEPLOYED":
        # Standard Deployed Retro
        retros.append({
            "agent": "CWD",
            "content": f"CWD Retro: Project '{project_name}' deployed successfully. Parallel planning and dev coordination succeeded."
        })
        retros.append({
            "agent": "Backend",
            "content": "Backend Retro: Enforced token stateless authentication. Went well: Clean route performance. Pitfalls: Schema modifications requested without DB approval. Next time: Proactively request DB Engineer approvals."
        })
        retros.append({
            "agent": "Frontend",
            "content": "Frontend Retro: Responsive styling layout rendering. Went well: Mobile loading speed pass. Pitfalls: Temporary styling updates due to API changes. Next time: Align API parameter changes before layout work starts."
        })
        retros.append({
            "agent": "QA",
            "content": "QA Retro: Gated execution test suite. Went well: 100% functional test passed. Pitfalls: None. Next time: Maintain independent validation loops."
        })
    else:
        # FAILED Retro
        retros.append({
            "agent": "CWD",
            "content": f"CWD Retro: Project '{project_name}' failed during audits. Multiple veto loops hit threshold limit."
        })
        retros.append({
            "agent": "Backend",
            "content": "Backend Retro: Dev loop halted. Went well: API contract changes approved. Pitfalls: Code failures unresolved. Next time: Implement early reviews of validation exceptions."
        })
        retros.append({
            "agent": "QA",
            "content": "QA Retro: Session timeout test suites. Went well: Blocked faulty builds. Pitfalls: Code modifications failed twice. Next time: Align debugging sessions earlier."
        })
        retros.append({
            "agent": "Security",
            "content": "Security Retro: Threat audit vulnerability. Went well: Detected SQL Injection alert. Pitfalls: Code loops failed. Next time: Ensure SQL parameters are sanitized by default."
        })

    saved_memories = []
    for r in retros:
        saved_m = await save_project_memory(
            memory_type="RETRO",
            agent=r["agent"],
            content=r["content"],
            run_id=run_id,
            metadata={"project_name": project_name, "final_status": status}
        )
        saved_memories.append(saved_m)
        
    return saved_memories
