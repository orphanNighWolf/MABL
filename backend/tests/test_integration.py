import asyncio
import uuid
import pytest
from sqlmodel import SQLModel, select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from langgraph.checkpoint.memory import MemorySaver

from backend.app.db import ProjectRun, ProjectArtifact, CWDLog, ProjectMessage, ProjectMemory
from backend.app.orchestrator.graph import compile_graph
from backend.app.queue.tasks import sync_graph_state_to_db
from backend.app.orchestrator.memory import save_project_memory

# Setup in-memory SQLite for testing relational data
TEST_DB_URL = "sqlite+aiosqlite:///:memory:"
engine = create_async_engine(TEST_DB_URL, echo=False)
async_session_maker = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

import backend.app.db
import backend.app.orchestrator.memory
import backend.app.queue.tasks

backend.app.db.engine = engine
backend.app.db.async_session_maker = async_session_maker
backend.app.orchestrator.memory.async_session_maker = async_session_maker
backend.app.queue.tasks.async_session_maker = async_session_maker

async def init_test_db():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

@pytest.mark.asyncio
async def test_responsibility_matrix_workflow():
    await init_test_db()
    
    # -------------------------------------------------------------
    # SEED MEMORIES
    # -------------------------------------------------------------
    print("\n[Test] Seeding past project memory history...")
    await save_project_memory(
        memory_type="CLIENT_PREFERENCE",
        agent="Frontend",
        content="Client prefers dark-mode dashboard interfaces and Outfit typography."
    )
    await save_project_memory(
        memory_type="BUG",
        agent="Security",
        content="Found recurring threat alert: SQL Injection in unparameterized query parameters."
    )
    
    # -------------------------------------------------------------
    # TEST CASE 1: Standard Success Flow (DEMO)
    # -------------------------------------------------------------
    print("\n=======================================================")
    print("TEST CASE 1: Standard Website Development Flow (DEMO)")
    print("=======================================================")
    
    run_id = uuid.uuid4()
    run_id_str = str(run_id)
    
    # Initialize run in relational DB
    async with async_session_maker() as session:
        new_run = ProjectRun(
            id=run_id,
            project_name="DEMO",
            status="PLANNING",
            thread_id=run_id_str
        )
        session.add(new_run)
        await session.commit()
    
    # Compile graph with MemorySaver checkpointer for testing
    checkpointer = MemorySaver()
    graph = compile_graph(checkpointer=checkpointer)
    config = {"configurable": {"thread_id": run_id_str}}
    
    initial_state = {
        "project_name": "DEMO",
        "run_id": run_id_str,
        "current_stage": "START",
        "status": "PLANNING",
        "specs": {},
        "codebase": {},
        "contracts": {},
        "test_results": {},
        "blockers": [],
        "deployment_url": "",
        "messages": [],
        "audit_logs": [],
        "client_approved": False,
        "client_feedback": ""
    }
    
    # Run the graph until the client approval gate interrupt
    print("[Test] Launching software development pipeline...")
    await graph.ainvoke(initial_state, config=config)
    
    # Retrieve current state from checkpointer
    graph_state = await graph.aget_state(config)
    print(f"[Test] State reached: {graph_state.next}")
    
    # Assert briefs are fanned out and security brief contains warnings
    briefs = graph_state.values.get("specs", {}).get("agent_briefs", {})
    assert briefs is not None
    assert "dark-mode" in briefs.get("Frontend", "")
    assert "SQL Injection" in briefs.get("Security", "")
    print("[Test] Verified localized briefings: Frontend contains 'dark-mode' preference; Security contains 'SQL Injection' warnings!")

    # Sync intermediate state to DB
    async with async_session_maker() as session:
        await sync_graph_state_to_db(session, run_id_str, graph_state.values)
        
        # Verify status in database is WAITING_FOR_CLIENT
        db_result = await session.execute(select(ProjectRun).where(ProjectRun.id == run_id))
        db_run = db_result.scalar_one()
        assert db_run.status == "WAITING_FOR_CLIENT"
        
        # Verify Inter-agent messages in DB
        msg_result = await session.execute(select(ProjectMessage).where(ProjectMessage.run_id == run_id))
        messages = msg_result.scalars().all()
        assert len(messages) > 0
        
        # Assert standard envelope fields on a requirement analyst message
        req_msg = [m for m in messages if m.from_agent == "Requirements Analyst"][0]
        assert req_msg.to_agent == "ALL"
        assert req_msg.msg_type == "SUBMIT"
        assert req_msg.subject == "Core Product Requirements Compiled"

    # Resume the graph with positive client sign-off
    print("[Test] Resuming graph with client approval...")
    await graph.aupdate_state(
        config,
        {
            "client_approved": True,
            "client_feedback": "Perfect landing page design, backend works cleanly.",
            "current_stage": "WAITING_FOR_CLIENT"
        },
        as_node="CWD"
    )
    
    # Re-invoke passing None to resume execution from interrupt
    await graph.ainvoke(None, config=config)
    
    # Check final state values
    final_graph_state = await graph.aget_state(config)
    print(f"[Test] Final status: {final_graph_state.values.get('status')}")
    assert final_graph_state.values.get('status') == "DEPLOYED"
    
    # Sync final status and verify report creation in DB
    async with async_session_maker() as session:
        await sync_graph_state_to_db(session, run_id_str, final_graph_state.values)
        
        # Verify ProjectMemory contains 4 retro entries saved at project close
        retro_result = await session.execute(
            select(ProjectMemory).where(ProjectMemory.run_id == run_id, ProjectMemory.memory_type == "RETRO")
        )
        retros = retro_result.scalars().all()
        assert len(retros) == 4
        print(f"[Test] Verified 4 Retro entries successfully saved in database for DEMO!")
        cwd_retro = [r for r in retros if r.agent == "CWD"][0]
        backend_retro = [r for r in retros if r.agent == "Backend"][0]
        assert "deployed successfully" in cwd_retro.content
        assert "stateless authentication" in backend_retro.content
        print(f"[Test] Verified retro content: CWD='{cwd_retro.content[:50]}...', Backend='{backend_retro.content[:50]}...'")

    # -------------------------------------------------------------
    # TEST CASE 2: Developer API Contract Change (CONTRACT_CHANGE)
    # -------------------------------------------------------------
    print("\n=======================================================")
    print("TEST CASE 2: Interface Contract Change (CONTRACT_CHANGE)")
    print("=======================================================")
    
    run_id_cc = uuid.uuid4()
    run_id_cc_str = str(run_id_cc)
    
    async with async_session_maker() as session:
        new_run_cc = ProjectRun(
            id=run_id_cc,
            project_name="CONTRACT_CHANGE",
            status="PLANNING",
            thread_id=run_id_cc_str
        )
        session.add(new_run_cc)
        await session.commit()
        
    config_cc = {"configurable": {"thread_id": run_id_cc_str}}
    initial_state_cc = {**initial_state, "project_name": "CONTRACT_CHANGE", "run_id": run_id_cc_str}
    
    # Execute graph.
    await graph.ainvoke(initial_state_cc, config=config_cc)
    
    state_cc = await graph.aget_state(config_cc)
    print(f"[Test] State reached: {state_cc.next}")
    assert state_cc.values.get('contracts', {}).get('api_contract_proposed') is True
    assert state_cc.values.get('contracts', {}).get('api_contract_approved_by_architect') is True
    assert state_cc.values.get('contracts', {}).get('db_schema_approved') is True

    # Verify audit logs in DB contain the CWD contract review log and messages
    async with async_session_maker() as session:
        await sync_graph_state_to_db(session, run_id_cc_str, state_cc.values)
        
        # Verify message broadcast envelope conversation flow: Backend (REQUEST) -> CWD (APPROVE) -> Frontend (SUBMIT)
        msg_result = await session.execute(select(ProjectMessage).where(ProjectMessage.run_id == run_id_cc))
        cc_messages = msg_result.scalars().all()
        assert len(cc_messages) > 0
        
        backend_reqs = [m for m in cc_messages if m.from_agent == "Backend Engineer" and m.msg_type == "REQUEST"]
        cwd_approves = [m for m in cc_messages if m.from_agent == "Chief Website Developer (CWD)" and m.msg_type == "APPROVE" and "API Contract" in m.subject]
        frontend_submits = [m for m in cc_messages if m.from_agent == "Frontend Engineer" and m.msg_type == "SUBMIT"]
        
        assert len(backend_reqs) > 0
        assert len(cwd_approves) > 0
        assert len(frontend_submits) > 0

    # -------------------------------------------------------------
    # TEST CASE 3: QA bugs found (BUG_REDO) -> Loop back to Dev
    # -------------------------------------------------------------
    print("\n=======================================================")
    print("TEST CASE 3: QA bug detected (BUG_REDO) -> Veto Loop")
    print("=======================================================")
    
    run_id_bug = uuid.uuid4()
    run_id_bug_str = str(run_id_bug)
    
    async with async_session_maker() as session:
        new_run_bug = ProjectRun(
            id=run_id_bug,
            project_name="BUG_REDO",
            status="PLANNING",
            thread_id=run_id_bug_str
        )
        session.add(new_run_bug)
        await session.commit()
        
    config_bug = {"configurable": {"thread_id": run_id_bug_str}}
    initial_state_bug = {**initial_state, "project_name": "BUG_REDO", "run_id": run_id_bug_str}
    
    # Run graph. QA reports functional bug. CWD vetoes. Reaches limit of 3 and terminates with ESCALATE.
    await graph.ainvoke(initial_state_bug, config=config_bug)
    
    state_bug = await graph.aget_state(config_bug)
    print(f"[Test] BUG_REDO state reached: {state_bug.next}")
    print(f"[Test] Status: {state_bug.values.get('status')}")
    
    # Sync and verify logs in DB
    async with async_session_maker() as session:
        await sync_graph_state_to_db(session, run_id_bug_str, state_bug.values)
        
        # Verify CWD logs ESCALATE message when loop limit is hit
        msg_result = await session.execute(select(ProjectMessage).where(ProjectMessage.run_id == run_id_bug))
        bug_messages = msg_result.scalars().all()
        escalates = [m for m in bug_messages if m.from_agent == "Chief Website Developer (CWD)" and m.msg_type == "ESCALATE"]
        assert len(escalates) > 0
        
        # Verify retro memory is saved at failure close
        retro_bug_result = await session.execute(
            select(ProjectMemory).where(ProjectMemory.run_id == run_id_bug, ProjectMemory.memory_type == "RETRO")
        )
        bug_retros = retro_bug_result.scalars().all()
        assert len(bug_retros) == 4
        print(f"[Test] Verified 4 Retro entries successfully saved in database for FAILED project BUG_REDO!")
        
        # Verify that candidate standing rule was saved since bug occurred twice
        standing_rule_result = await session.execute(
            select(ProjectMemory).where(ProjectMemory.run_id == run_id_bug, ProjectMemory.memory_type == "BUG")
        )
        standing_rules = standing_rule_result.scalars().all()
        assert len(standing_rules) == 1
        assert "Candidate Standing Rule" in standing_rules[0].content
        print(f"[Test] Verified Candidate Standing Rule saved in database for BUG_REDO: '{standing_rules[0].content}'")

    # -------------------------------------------------------------
    # TEST CASE 4: Security Vulnerability (VULN) -> QA Independent Verification
    # -------------------------------------------------------------
    print("\n=======================================================")
    print("TEST CASE 4: Security vulnerability (VULN) -> QA Independent Verification")
    print("=======================================================")
    
    run_id_vuln = uuid.uuid4()
    run_id_vuln_str = str(run_id_vuln)
    
    async with async_session_maker() as session:
        new_run_vuln = ProjectRun(
            id=run_id_vuln,
            project_name="VULN",
            status="PLANNING",
            thread_id=run_id_vuln_str
        )
        session.add(new_run_vuln)
        await session.commit()
        
    config_vuln = {"configurable": {"thread_id": run_id_vuln_str}}
    initial_state_vuln = {**initial_state, "project_name": "VULN", "run_id": run_id_vuln_str}
    
    # 1. Run graph. Security Engineer raises vulnerability. CWD vetoes. Loops back.
    print("[Test] Running first loop... Security Engineer reports SQL injection.")
    await graph.ainvoke(initial_state_vuln, config=config_vuln)
    
    # Verify candidate standing rule was saved for security vulns during first run veto loops
    async with async_session_maker() as session:
        standing_sec_result = await session.execute(
            select(ProjectMemory).where(ProjectMemory.run_id == run_id_vuln, ProjectMemory.memory_type == "BUG")
        )
        standing_sec_rules = standing_sec_result.scalars().all()
        assert len(standing_sec_rules) == 1
        assert "Candidate Standing Rule" in standing_sec_rules[0].content
        print(f"[Test] Verified Candidate Standing Rule saved in database for VULN: '{standing_sec_rules[0].content}'")
    
    # 2. Simulate Backend applying a fix, but Security cannot self-approve.
    # We update state to trigger fix and resume.
    print("[Test] Backend applies security fix. Resuming to QA Independent Validation.")
    await graph.aupdate_state(
        config_vuln,
        {
            "contracts": {"security_fix_applied": True},
            "current_stage": "DEVELOPING",
            "revision_count": 0,
            "status": "DEVELOPING"
        },
        as_node="CWD"
    )
    
    # Re-run graph. Security Engineer reviews and notes restriction (cannot self-approve).
    # QA Engineer reviews, independently validates security resolution, clears vuln list.
    await graph.ainvoke(None, config=config_vuln)
    
    state_vuln2 = await graph.aget_state(config_vuln)
    print(f"[Test] Stage reached: {state_vuln2.next}")
    
    # Check that vulnerabilities list is now empty (cleared by QA Engineer node!)
    vulns = state_vuln2.values.get("test_results", {}).get("security_vulnerabilities", [])
    assert len(vulns) == 0
    assert state_vuln2.values.get("test_results", {}).get("security_resolved") is True
    
    # Sync and verify in DB
    async with async_session_maker() as session:
        await sync_graph_state_to_db(session, run_id_vuln_str, state_vuln2.values)
        
        # Verify message records: Security (REJECT) -> QA (APPROVE)
        msg_result = await session.execute(select(ProjectMessage).where(ProjectMessage.run_id == run_id_vuln))
        vuln_messages = msg_result.scalars().all()
        
        sec_rejects = [m for m in vuln_messages if m.from_agent == "Security Engineer" and m.msg_type == "REJECT"]
        qa_approves = [m for m in vuln_messages if m.from_agent == "QA Engineer" and m.msg_type == "APPROVE"]
        
        assert len(sec_rejects) > 0
        assert len(qa_approves) > 0

    # -------------------------------------------------------------
    # TEST CASE 5: SECRETS FILTER SANITIZATION
    # -------------------------------------------------------------
    print("\n=======================================================")
    print("TEST CASE 5: Secrets Sanitization Verification")
    print("=======================================================")
    
    # Test valid memory payload
    valid_payload = "Standard user styling guidelines for CSS grid spacing."
    saved_m = await save_project_memory("CLIENT_PREFERENCE", "ALL", valid_payload)
    assert saved_m.content == valid_payload
    print("[Test] Verified valid memory saves successfully.")
    
    # Test invalid API keys and passwords blocked
    secret_payloads = [
        "This is an api_key = key_abcdef1234567890secrettoken",
        "Found password: my_super_secret_db_password",
        "Access tokens: bearer secretJWTTokenHere",
        "AWS secrets token = 12345abc"
    ]
    
    for payload in secret_payloads:
        with pytest.raises(ValueError) as excinfo:
            await save_project_memory("CLIENT_PREFERENCE", "ALL", payload)
        assert "Forbidden: Memory content contains sensitive credentials" in str(excinfo.value)
        print(f"[Test] Successfully blocked secret pattern: '{payload[:30]}...'")
        
    # -------------------------------------------------------------
    # TEST CASE 6: GOVERNANCE RULES VERIFICATION
    # -------------------------------------------------------------
    print("\n=======================================================")
    print("TEST CASE 6: Governance Rules Precedence & Conflicts")
    print("=======================================================")
    
    # 6.1 Rule 4 Override Precedence (Security blocks deployment over Client Approval)
    print("[Test] Verifying Rule 4: Security vulnerabilities block deployment despite client approval...")
    from backend.app.orchestrator.nodes.CWD import cwd_node
    
    sec_blocked_state = {
        "project_name": "GOV_RULE_4",
        "run_id": str(uuid.uuid4()),
        "current_stage": "SECURITY_REVIEW",
        "status": "SECURITY_REVIEW",
        "specs": {},
        "codebase": {},
        "contracts": {},
        "test_results": {"security_vulnerabilities": ["High-severity SQL injection flag"]},
        "blockers": [],
        "client_approved": True, # Client says yes!
        "client_feedback": "Looks good, deploy it."
    }
    
    res_state = await cwd_node(sec_blocked_state)
    # Assert CWD overrides client approval and redirects back to DEVELOPING due to security vuln!
    assert res_state["current_stage"] == "DEVELOPING"
    assert res_state["status"] == "DEVELOPING"
    print("[Test] Verified: Security vulnerability successfully blocked deployment and overrode client approval!")

    # 6.2 Rule 6 Architectural Conflict Precedents
    print("[Test] Verifying Rule 6: Chief resolves architectural conflict and logs precedent memory...")
    conflict_state = {
        "project_name": "GOV_RULE_6",
        "run_id": str(uuid.uuid4()),
        "current_stage": "DEVELOPING",
        "status": "DEVELOPING",
        "specs": {},
        "codebase": {},
        "contracts": {"arch_conflict_proposed": True},
        "test_results": {},
        "blockers": []
    }
    
    res_conflict = await cwd_node(conflict_state)
    assert res_conflict["contracts"].get("arch_conflict_resolved") is True
    print("[Test] Verified: CWD successfully resolved conflict.")
    
    # Verify that conflict resolution is saved as ARCHITECTURE memory type in DB
    async with async_session_maker() as session:
        result = await session.execute(
            select(ProjectMemory).where(ProjectMemory.run_id == uuid.UUID(conflict_state["run_id"]), ProjectMemory.memory_type == "ARCHITECTURE")
        )
        memories = result.scalars().all()
        assert len(memories) == 1
        assert "Chief Decision Precedent" in memories[0].content
        assert "stateless token authentication" in memories[0].content
        assert "Session cookies" in memories[0].content # Rejected alternative
        print(f"[Test] Verified database architectural precedent: {memories[0].content[:60]}...")
        
    # -------------------------------------------------------------
    # TEST CASE 7: HUMAN OVERRIDE VERIFICATION
    # -------------------------------------------------------------
    print("\n=======================================================")
    print("TEST CASE 7: Human Override Security Bypass Rules")
    print("=======================================================")
    
    # 7.1 Human override passes when client accepts security risk explicitly
    print("[Test] Verifying: written security risk acceptance override succeeds...")
    override_run_id = uuid.uuid4()
    override_state = {
        "project_name": "HUMAN_OVERRIDE_OK",
        "run_id": str(override_run_id),
        "current_stage": "SECURITY_REVIEW",
        "status": "SECURITY_REVIEW",
        "specs": {},
        "codebase": {},
        "contracts": {},
        "test_results": {"security_vulnerabilities": ["Critical SQL injection threat"]},
        "blockers": [],
        "client_feedback": "We accept security risk for local development deployments."
    }
    
    res_override = await cwd_node(override_state)
    assert len(res_override["test_results"].get("security_vulnerabilities", [])) == 0
    assert res_override["current_stage"] == "QA_TESTING" # Bypassed to next stage!
    print("[Test] Verified: Written risk acceptance cleared vulnerability block and gated to QA!")
    
    # Verify that rationale is preserved in database memories
    async with async_session_maker() as session:
        result_mem = await session.execute(
            select(ProjectMemory).where(ProjectMemory.run_id == override_run_id, ProjectMemory.memory_type == "CLIENT_PREFERENCE")
        )
        override_mems = result_mem.scalars().all()
        assert len(override_mems) == 1
        assert "Human Override Risk Acceptance" in override_mems[0].content
        assert "We accept security risk" in override_mems[0].content
        print(f"[Test] Verified override rationale saved in DB: '{override_mems[0].content}'")
        
    print("[Test] All governance & human override rules verification cases passed!")

if __name__ == "__main__":
    asyncio.run(test_responsibility_matrix_workflow())
