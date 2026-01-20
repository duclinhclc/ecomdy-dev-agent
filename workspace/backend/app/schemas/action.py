
from typing import Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel
from app.models.action import RiskLevel, ActionStatus

# --- Action Definitions ---
class ActionBase(BaseModel):
    platform: str
    action_type: str
    name: str
    description: Optional[str] = None
    parameters_schema: Optional[Dict[str, Any]] = {}
    risk_level: Optional[str] = RiskLevel.MEDIUM.value
    requires_approval: Optional[bool] = True

class ActionCreate(ActionBase):
    pass

class Action(ActionBase):
    id: int
    created_at: datetime
    class Config:
        orm_mode = True

# --- Action Requests ---
class ActionRequestBase(BaseModel):
    action_id: int
    worker_id: int
    parameters: Dict[str, Any]
    reasoning: Optional[str] = None

class ActionRequestCreate(ActionRequestBase):
    pass

class ActionRequest(ActionRequestBase):
    id: int
    tenant_id: int
    status: str
    created_at: datetime
    executed_at: Optional[datetime]
    result: Optional[Dict[str, Any]]
    
    class Config:
        orm_mode = True

class ActionRequestApproval(BaseModel):
    approved: bool # True = Approve, False = Reject
