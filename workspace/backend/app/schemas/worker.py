
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel

class AIWorkerBase(BaseModel):
    name: str
    role: str
    seniority: Optional[str] = "junior"
    responsibilities: Optional[List[str]] = []
    kpis: Optional[Dict[str, Any]] = {}
    personality: Optional[Dict[str, Any]] = {}

class AIWorkerCreate(AIWorkerBase):
    connector_ids: Optional[List[int]] = []

class AIWorkerUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    status: Optional[str] = None
    responsibilities: Optional[List[str]] = None
    kpis: Optional[Dict[str, Any]] = None
    connector_ids: Optional[List[int]] = None

class AIWorker(AIWorkerBase):
    id: int
    tenant_id: int
    status: str
    avatar_url: Optional[str] = None
    connector_ids: List[int] = []
    created_at: datetime
    
    class Config:
        orm_mode = True
