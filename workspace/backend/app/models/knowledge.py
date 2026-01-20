
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.db import Base

class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    content_type = Column(String, default="text") # text, url, file
    
    tags = Column(JSON, default=[]) # List of strings
    metadata_info = Column(JSON, default={}) # Renamed from metadata to avoid SQLAlchemy conflict
    
    # Embeddings - In a real prod app with pgvector, this would be VECTOR type
    # For this MVP/Docker setup without ensuring pgvector extension, we'll store as JSON/Array
    embedding = Column(JSON, nullable=True) 

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    tenant = relationship("Tenant")
