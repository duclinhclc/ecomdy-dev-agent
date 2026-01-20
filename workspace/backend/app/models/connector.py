
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.db import Base

class Connector(Base):
    __tablename__ = "connectors"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    platform = Column(String, nullable=False) # tiktok, facebook, shopify
    name = Column(String, nullable=False) # e.g. "My TikTok Account"
    
    # Auth Data
    access_token = Column(String, nullable=True)
    refresh_token = Column(String, nullable=True)
    token_expires_at = Column(DateTime(timezone=True), nullable=True)
    account_id = Column(String, nullable=True) # External Account ID
    
    is_active = Column(Boolean, default=True)
    last_sync_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Config
    config = Column(JSON, default={})

    tenant = relationship("Tenant", back_populates="connectors")

# Update Tenant model to include relationship
# We do this by importing Tenant in this file? No, circular dependency.
# Best practice is to define relationships in one place or use string reference.
# We used string "Tenant" above.
