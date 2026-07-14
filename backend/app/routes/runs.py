import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.db import get_async_db, ProjectRun, CWDLog
from backend.app.redis_client import get_redis_pool

router = APIRouter(prefix="/runs", tags=["Runs"])

class RunCreate(BaseModel):
    project_name: str
    ticker: Optional[str] = None  # Backward compatibility mapping

class HumanApprovalRequest(BaseModel):
    approved: bool
    feedback: str

@router.post("/", response_model=ProjectRun)
async def start_project_run(
    payload: RunCreate,
    db: AsyncSession = Depends(get_async_db),
    redis_pool = Depends(get_redis_pool)
):
    # Map project_name from ticker if project_name not supplied or empty
    project_name = payload.project_name or payload.ticker
    if not project_name:
        raise HTTPException(status_code=400, detail="Project name must not be empty.")

    project_name = project_name.strip()
    run_id = uuid.uuid4()
    thread_id = str(run_id)

    # 1. Store run initial state in Postgres database
    new_run = ProjectRun(
        id=run_id,
        project_name=project_name,
        status="PLANNING",
        thread_id=thread_id
    )
    db.add(new_run)
    await db.commit()
    await db.refresh(new_run)

    # 2. Dispatch task to Redis queue. Task expects 'ticker' argument (representing project name)
    await redis_pool.enqueue_job("run_analysis_task", ticker=project_name, run_id_str=thread_id)
    print(f"[API] Dispatched run_analysis_task (Website Dev) for project_name={project_name}, run_id={run_id} to arq.")

    return new_run

@router.get("/", response_model=List[ProjectRun])
async def list_project_runs(
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(select(ProjectRun).order_by(ProjectRun.created_at.desc()))
    return result.scalars().all()

@router.get("/{run_id}")
async def get_run_details(
    run_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_db)
):
    # Fetch run along with its CWD logs and artifacts
    result = await db.execute(
        select(ProjectRun)
        .where(ProjectRun.id == run_id)
        .options(selectinload(ProjectRun.logs))
        .options(selectinload(ProjectRun.artifacts))
    )
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Project run not found.")
    
    return {
        "id": run.id,
        "project_name": run.project_name,
        "status": run.status,
        "thread_id": run.thread_id,
        "created_at": run.created_at,
        "updated_at": run.updated_at,
        "logs": run.logs,
        "artifacts": run.artifacts
    }

@router.post("/{run_id}/approve")
async def approve_project_run(
    run_id: uuid.UUID,
    payload: HumanApprovalRequest,
    db: AsyncSession = Depends(get_async_db),
    redis_pool = Depends(get_redis_pool)
):
    # 1. Verify run exists and is currently waiting for client approval
    result = await db.execute(select(ProjectRun).where(ProjectRun.id == run_id))
    run = result.scalar_one_or_none()
    
    if not run:
        raise HTTPException(status_code=404, detail="Project run not found.")
    
    if run.status != "WAITING_FOR_CLIENT":
        raise HTTPException(
            status_code=400, 
            detail=f"Run is not in WAITING_FOR_CLIENT state (current status: {run.status})."
        )

    # 2. Update status to RUNNING in database before task starts
    run.status = "RUNNING"
    db.add(run)
    await db.commit()
    await db.refresh(run)

    # 3. Dispatch task to resume execution
    await redis_pool.enqueue_job(
        "resume_analysis_task",
        run_id_str=str(run_id),
        approved=payload.approved,
        feedback=payload.feedback
    )
    print(f"[API] Dispatched resume_analysis_task for run_id={run_id} to arq.")

    return {"message": "Client approval processed. Resuming pipeline.", "run": run}
