import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.app.db import get_async_db, ProjectArtifact, ProjectRun

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/", response_model=List[ProjectArtifact])
async def list_reports(
    db: AsyncSession = Depends(get_async_db)
):
    result = await db.execute(select(ProjectArtifact).order_by(ProjectArtifact.created_at.desc()))
    return result.scalars().all()

@router.get("/{report_id}")
async def get_report_details(
    report_id: uuid.UUID,
    db: AsyncSession = Depends(get_async_db)
):
    # Fetch project artifact along with its parent run and the logs inside that run
    result = await db.execute(
        select(ProjectArtifact)
        .where(ProjectArtifact.id == report_id)
        .options(selectinload(ProjectArtifact.run).selectinload(ProjectRun.logs))
    )
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="Project report artifact not found.")
        
    return {
        "id": report.id,
        "run_id": report.run_id,
        "specs": report.specs,
        "codebase": report.codebase,
        "test_results": report.test_results,
        "deployment_url": report.deployment_url,
        "created_at": report.created_at,
        "run": {
            "id": report.run.id,
            "project_name": report.run.project_name,
            "status": report.run.status,
            "created_at": report.run.created_at,
            "updated_at": report.run.updated_at,
            "logs": report.run.logs
        }
    }
