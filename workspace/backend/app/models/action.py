
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.db import Base
import enum

class RiskLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class ActionStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXECUTED = "executed"
    FAILED = "failed"

class Action(Base):
    __tablename__ = "actions"

    id = Column(Integer, primary_key=True, index=True)
    platform = Column(String, nullable=False) # tiktok, shopify
    action_type = Column(String, nullable=False) # pause_campaign, update_budget
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    
    # Validation schema (JSON schema or just simple dict)
    parameters_schema = Column(JSON, default={})
    
    risk_level = Column(String, default=RiskLevel.MEDIUM.value)
    requires_approval = Column(Boolean, default=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ActionRequest(Base):
    __tablename__ = "action_requests"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    worker_id = Column(Integer, ForeignKey("ai_workers.id"), nullable=False)
    action_id = Column(Integer, ForeignKey("actions.id"), nullable=False)
    
    # Instance Data
    parameters = Column(JSON, default={})
    reasoning = Column(String, nullable=True)
    status = Column(String, default=ActionStatus.PENDING.value)
    
    # Approval
    approved_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Execution
    executed_at = Column(DateTime(timezone=True), nullable=True)
    result = Column(JSON, nullable=True)
    error_message = Column(String, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    tenant = relationship("Tenant", back_populates="action_requests")
    worker = relationship("AIWorker")
    action = relationship("Action")
    approved_by = relationship("User")
