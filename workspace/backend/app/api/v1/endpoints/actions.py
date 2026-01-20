
from typing import Any, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api import deps
from app.models.action import Action, ActionRequest, ActionStatus, RiskLevel
from app.models.auth import User
from app.models.worker import AIWorker
from app.schemas.action import (
    Action as ActionSchema, 
    ActionCreate, 
    ActionRequest as ActionRequestSchema, 
    ActionRequestCreate, 
    ActionRequestApproval
)

router = APIRouter()

# --- Actions (Definitions) ---

@router.get("/", response_model=List[ActionSchema])
def read_actions(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    List all globally available actions.
    """
    actions = db.query(Action).offset(skip).limit(limit).all()
    return actions

@router.post("/", response_model=ActionSchema)
def create_action(
    *,
    db: Session = Depends(deps.get_db),
    action_in: ActionCreate,
    # In a real app, strict Admin check here
) -> Any:
    """
    Create a new global action definition (Admin only).
    """
    action = Action(**action_in.dict())
    db.add(action)
    db.commit()
    db.refresh(action)
    return action

# --- Action Requests ---

@router.get("/requests", response_model=List[ActionRequestSchema])
def read_action_requests(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve action requests for current tenant.
    """
    requests = db.query(ActionRequest).filter(
        ActionRequest.tenant_id == current_user.tenant_id
    ).offset(skip).limit(limit).all()
    return requests

@router.post("/requests", response_model=ActionRequestSchema)
def create_action_request(
    *,
    db: Session = Depends(deps.get_db),
    request_in: ActionRequestCreate,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    AI Worker creates a request to execute an action.
    """
    # Verify worker belongs to tenant
    worker = db.query(AIWorker).filter(
        AIWorker.id == request_in.worker_id,
        AIWorker.tenant_id == current_user.tenant_id
    ).first()
    if not worker:
        raise HTTPException(status_code=400, detail="Worker not found or access denied")

    action_request = ActionRequest(
        tenant_id=current_user.tenant_id,
        worker_id=request_in.worker_id,
        action_id=request_in.action_id,
        parameters=request_in.parameters,
        reasoning=request_in.reasoning,
        status=ActionStatus.PENDING.value
    )
    db.add(action_request)
    db.commit()
    db.refresh(action_request)
    return action_request

@router.patch("/requests/{request_id}/approve", response_model=ActionRequestSchema)
def approve_action_request(
    request_id: int,
    approval: ActionRequestApproval,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Approve or Reject an action request.
    If Approved, this is where execution logic would be triggered.
    """
    req = db.query(ActionRequest).filter(
        ActionRequest.id == request_id,
        ActionRequest.tenant_id == current_user.tenant_id
    ).first()
    if not req:
        raise HTTPException(status_code=404, detail="Request not found")
    
    if req.status != ActionStatus.PENDING.value:
        raise HTTPException(status_code=400, detail="Request is already processed")

    if approval.approved:
        req.status = ActionStatus.APPROVED.value
        req.approved_by_id = current_user.id
        req.approved_at = datetime.utcnow()
        
        # MOCK EXECUTION FOR NOW
        req.status = ActionStatus.EXECUTED.value
        req.executed_at = datetime.utcnow()
        req.result = {"status": "success", "mock_data": "Campaign paused successfully"}
    else:
        req.status = ActionStatus.REJECTED.value
        req.approved_by_id = current_user.id
        req.approved_at = datetime.utcnow()

    db.add(req)
    db.commit()
    db.refresh(req)
    return req
