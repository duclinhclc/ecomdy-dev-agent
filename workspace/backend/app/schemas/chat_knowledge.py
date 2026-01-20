
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel

# --- Knowledge Base ---
class KnowledgeBaseBase(BaseModel):
    title: str
    content: str
    tags: Optional[List[str]] = []

class KnowledgeBaseCreate(KnowledgeBaseBase):
    pass

class KnowledgeBase(KnowledgeBaseBase):
    id: int
    tenant_id: int
    created_at: datetime
    class Config:
        orm_mode = True

# --- Chat ---
class ChatMessageBase(BaseModel):
    content: str

class ChatMessageCreate(ChatMessageBase):
    pass

class ChatMessage(ChatMessageBase):
    id: int
    conversation_id: int
    sender_type: str
    created_at: datetime
    class Config:
        orm_mode = True

class ChatConversationBase(BaseModel):
    worker_id: int
    title: Optional[str] = None

class ChatConversationCreate(ChatConversationBase):
    pass

class ChatConversation(ChatConversationBase):
    id: int
    user_id: int
    created_at: datetime
    class Config:
        orm_mode = True
