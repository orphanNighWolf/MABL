import uuid
from datetime import datetime
from sqlmodel import select
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from backend.app.db import (
    async_session_maker,
    ProjectRun,
    ProjectArtifact,
    CWDLog,
    ProjectMessage,
    PSYG_DB_URL
)
from backend.app.orchestrator.graph import compile_graph

async def sync_graph_state_to_db(session, run_id_str: str, state_values: dict):
    """
    Helper function to synchronise the LangGraph state values back into
    the queryable PostgreSQL project tables.
    """
    run_uuid = uuid.UUID(run_id_str)
    
    # 1. Fetch the ProjectRun
    result = await session.execute(select(ProjectRun).where(ProjectRun.id == run_uuid))
    db_run = result.scalar_one_or_none()
    
    if not db_run:
        print(f"[Sync] Project run {run_id_str} not found in DB.")
        return

    # Update status and timestamp
    db_run.status = state_values.get("status", "PLANNING")
    db_run.updated_at = datetime.utcnow()
    session.add(db_run)
    
    # 2. Sync CWD logs
    db_logs_result = await session.execute(select(CWDLog).where(CWDLog.run_id == run_uuid))
    existing_log_ids = {str(log.id) for log in db_logs_result.scalars().all()}
    
    state_logs = state_values.get("audit_logs", [])
    for log in state_logs:
        log_id = log.get("id")
        if log_id not in existing_log_ids:
            new_log = CWDLog(
                id=uuid.UUID(log_id) if log_id else uuid.uuid4(),
                run_id=run_uuid,
                agent=log.get("agent", "System"),
                action=log.get("action", "REPORT"),
                content=log.get("content", ""),
                created_at=datetime.utcnow()
            )
            session.add(new_log)

    # 3. Create Artifact if final state reached (DEPLOYED, FAILED) or stage complete
    final_statuses = ["DEPLOYED", "FAILED"]
    if db_run.status in final_statuses or state_values.get("current_stage") == "COMPLETE":
        # Check if artifact already exists
        art_result = await session.execute(select(ProjectArtifact).where(ProjectArtifact.run_id == run_uuid))
        existing_art = art_result.scalar_one_or_none()
        
        if not existing_art:
            new_art = ProjectArtifact(
                id=uuid.uuid4(),
                run_id=run_uuid,
                specs=state_values.get("specs", {}),
                codebase=state_values.get("codebase", {}),
                test_results=state_values.get("test_results", {}),
                deployment_url=state_values.get("deployment_url", ""),
                created_at=datetime.utcnow()
            )
            session.add(new_art)
            print(f"[Sync] Saved finalized project artifact for '{db_run.project_name}' (status: {db_run.status}).")
            
    # 4. Sync Inter-agent messages
    db_msgs_result = await session.execute(select(ProjectMessage).where(ProjectMessage.run_id == run_uuid))
    existing_msg_ids = {str(msg.id) for msg in db_msgs_result.scalars().all()}
    
    state_msgs = state_values.get("messages", [])
    for msg in state_msgs:
        msg_id = msg.get("id")
        if msg_id not in existing_msg_ids:
            new_msg = ProjectMessage(
                id=uuid.UUID(msg_id) if msg_id else uuid.uuid4(),
                run_id=run_uuid,
                from_agent=msg.get("from_agent", ""),
                to_agent=msg.get("to_agent", ""),
                msg_type=msg.get("msg_type", ""),
                subject=msg.get("subject", ""),
                context=msg.get("context", ""),
                payload=msg.get("payload", ""),
                risk=msg.get("risk", ""),
                action_needed=msg.get("action_needed", ""),
                priority=msg.get("priority", ""),
                created_at=datetime.utcnow()
            )
            session.add(new_msg)
            
    await session.commit()

async def run_analysis_task(ctx, ticker: str, run_id_str: str):
    """
    arq task: starts a new software development thread in LangGraph and runs it
    until it finishes or hits an interrupt before client approval.
    Note: ticker is mapped to project_name to preserve queue signature.
    """
    print(f"\n[Queue Task] Starting project analysis for name={ticker}, run_id={run_id_str}")
    
    async with AsyncPostgresSaver.from_conn_string(PSYG_DB_URL) as saver:
        graph = compile_graph(checkpointer=saver)
        config = {"configurable": {"thread_id": run_id_str}}
        
        # Initial state setup
        initial_state = {
            "project_name": ticker,
            "run_id": run_id_str,
            "current_stage": "START",
            "status": "PLANNING",
            "specs": {},
            "codebase": {},
            "contracts": {},
            "test_results": {},
            "blockers": [],
            "deployment_url": "",
            "audit_logs": [],
            "client_approved": False,
            "client_feedback": ""
        }
        
        # Run graph. It executes until client approval gate interrupt or completion
        try:
            await graph.ainvoke(initial_state, config=config)
            
            # Fetch latest state
            current_state = await graph.aget_state(config)
            
            async with async_session_maker() as session:
                await sync_graph_state_to_db(session, run_id_str, current_state.values)
                
        except Exception as e:
            print(f"[Queue Task] Error running project graph: {e}")
            async with async_session_maker() as session:
                run_uuid = uuid.UUID(run_id_str)
                result = await session.execute(select(ProjectRun).where(ProjectRun.id == run_uuid))
                db_run = result.scalar_one_or_none()
                if db_run:
                    db_run.status = "FAILED"
                    db_run.updated_at = datetime.utcnow()
                    session.add(db_run)
                    
                    log = CWDLog(
                        id=uuid.uuid4(),
                        run_id=run_uuid,
                        agent="System Worker",
                        action="VETO",
                        content=f"Workflow engine crashed: {e}",
                        created_at=datetime.utcnow()
                    )
                    session.add(log)
                    await session.commit()

async def resume_analysis_task(ctx, run_id_str: str, approved: bool, feedback: str):
    """
    arq task: resumes a paused project analysis run after client approval decision.
    """
    print(f"\n[Queue Task] Resuming project for run_id={run_id_str}, approved={approved}")
    
    async with AsyncPostgresSaver.from_conn_string(PSYG_DB_URL) as saver:
        graph = compile_graph(checkpointer=saver)
        config = {"configurable": {"thread_id": run_id_str}}
        
        try:
            # Update state with human input
            await graph.aupdate_state(
                config,
                {
                    "client_approved": approved,
                    "client_feedback": feedback,
                    "current_stage": "WAITING_FOR_CLIENT"
                },
                as_node="CWD"  # Update state prior to client_approval execution
            )
            
            # Resume execution
            await graph.ainvoke(None, config=config)
            
            # Sync state back to PostgreSQL
            current_state = await graph.aget_state(config)
            
            async with async_session_maker() as session:
                await sync_graph_state_to_db(session, run_id_str, current_state.values)
                
        except Exception as e:
            print(f"[Queue Task] Error resuming project graph: {e}")
            async with async_session_maker() as session:
                run_uuid = uuid.UUID(run_id_str)
                result = await session.execute(select(ProjectRun).where(ProjectRun.id == run_uuid))
                db_run = result.scalar_one_or_none()
                if db_run:
                    db_run.status = "FAILED"
                    db_run.updated_at = datetime.utcnow()
                    session.add(db_run)
                    await session.commit()
