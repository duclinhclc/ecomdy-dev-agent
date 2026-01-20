
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.db import Base

class AIWorker(Base):
    __tablename__ = "ai_workers"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    
    name = Column(String, nullable=False)
    role = Column(String, nullable=False) # e.g. "Ad Specialist"
    seniority = Column(String, default="junior") # junior, mid, senior
    avatar_url = Column(String, nullable=True)
    
    # Configuration
    responsibilities = Column(JSON, default=[]) # List of strings
    kpis = Column(JSON, default={}) # Key Performance Indicators
    personality = Column(JSON, default={}) # Tone, style
    
    # State
    status = Column(String, default="active") # active, paused, archived
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    tenant = relationship("Tenant", back_populates="workers")
    # Link to connectors (Many-to-Many ideally, but for MVP storing IDs in JSON or Array is simpler)
    # We will use a proper separate association table if needed, for now let's stick to simple logic.
    connector_ids = Column(JSON, default=[]) 
