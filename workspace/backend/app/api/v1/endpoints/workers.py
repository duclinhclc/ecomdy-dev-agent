
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api import deps
from app.models.worker import AIWorker
from app.models.auth import User
from app.schemas.worker import AIWorker as AIWorkerSchema, AIWorkerCreate, AIWorkerUpdate

router = APIRouter()

@router.get("/", response_model=List[AIWorkerSchema])
def read_workers(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve AI Workers for current tenant.
    """
    workers = db.query(AIWorker).filter(
        AIWorker.tenant_id == current_user.tenant_id
    ).offset(skip).limit(limit).all()
    return workers

@router.post("/", response_model=AIWorkerSchema)
def create_worker(
    *,
    db: Session = Depends(deps.get_db),
    worker_in: AIWorkerCreate,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Create new AI Worker.
    """
    worker = AIWorker(
        **worker_in.dict(),
        tenant_id=current_user.tenant_id
    )
    db.add(worker)
    db.commit()
    db.refresh(worker)
    return worker

@router.get("/{worker_id}", response_model=AIWorkerSchema)
def read_worker(
    worker_id: int,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get generic worker details.
    """
    worker = db.query(AIWorker).filter(
        AIWorker.id == worker_id,
        AIWorker.tenant_id == current_user.tenant_id
    ).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    return worker

@router.post("/{worker_id}/think", response_model=Any)
def worker_think(
    worker_id: int,
    task_description: str,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Trigger the AI Worker's brain to think about a task.
    """
    worker = db.query(AIWorker).filter(
        AIWorker.id == worker_id,
        AIWorker.tenant_id == current_user.tenant_id
    ).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")
    
    from app.services.brain import brain_service
    # Mock context data for now
    context = {"available_connectors": len(worker.connector_ids)}
    
    response = brain_service.think(worker, task_description, context)
    return {"thought": response}
