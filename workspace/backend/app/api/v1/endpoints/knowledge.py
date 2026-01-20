
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api import deps
from app.models.knowledge import KnowledgeBase
from app.models.auth import User
from app.schemas.chat_knowledge import KnowledgeBase as KBSchema, KnowledgeBaseCreate

router = APIRouter()

@router.get("/", response_model=List[KBSchema])
def read_knowledge_items(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    List knowledge base items.
    """
    items = db.query(KnowledgeBase).filter(
        KnowledgeBase.tenant_id == current_user.tenant_id
    ).offset(skip).limit(limit).all()
    return items

@router.post("/", response_model=KBSchema)
def create_knowledge_item(
    *,
    db: Session = Depends(deps.get_db),
    item_in: KnowledgeBaseCreate,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Ingest a new document into the Knowledge Base.
    (Mocking embedding generation for now).
    """
    # Mock embedding generation
    mock_embedding = [0.1] * 1536 
    
    item = KnowledgeBase(
        **item_in.dict(),
        tenant_id=current_user.tenant_id,
        embedding=mock_embedding
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@router.post("/search", response_model=List[KBSchema])
def search_knowledge(
    query: str,
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Semantic search (Mocked).
    """
    # In reality, we would embed the query and use pgvector/pinecone
    # returning all for now as mock
    items = db.query(KnowledgeBase).filter(
        KnowledgeBase.tenant_id == current_user.tenant_id
    ).limit(5).all()
    return items
