
from typing import Optional, Dict
from datetime import datetime
from pydantic import BaseModel

class ConnectorBase(BaseModel):
    platform: str
    name: str
    config: Optional[Dict] = {}

class ConnectorCreate(ConnectorBase):
    pass

class ConnectorUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None
    config: Optional[Dict] = None

class Connector(ConnectorBase):
    id: int
    tenant_id: int
    is_active: bool
    last_sync_at: Optional[datetime] = None
    account_id: Optional[str] = None
    
    class Config:
        orm_mode = True

class ConnectorOAuthUrl(BaseModel):
    url: str
