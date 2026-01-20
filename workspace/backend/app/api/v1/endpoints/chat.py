
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from app.api import deps
from app.core.db import SessionLocal
from app.models.chat import ChatConversation, ChatMessage, MessageSender
from app.models.auth import User
from app.models.worker import AIWorker
from app.schemas.chat_knowledge import ChatConversation as ChatConvSchema, ChatConversationCreate, ChatMessage as ChatMsgSchema

router = APIRouter()

@router.get("/conversations", response_model=List[ChatConvSchema])
def read_conversations(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    List active conversations.
    """
    convs = db.query(ChatConversation).filter(
        ChatConversation.tenant_id == current_user.tenant_id
    ).offset(skip).limit(limit).all()
    return convs

@router.post("/conversations", response_model=ChatConvSchema)
def create_conversation(
    *,
    db: Session = Depends(deps.get_db),
    conv_in: ChatConversationCreate,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Start a new conversation with an AI Worker.
    """
    conv = ChatConversation(
        tenant_id=current_user.tenant_id,
        user_id=current_user.id,
        worker_id=conv_in.worker_id,
        title=conv_in.title or "New Chat"
    )
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv

# --- WebSocket Manager ---
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_text(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

manager = ConnectionManager()

@router.websocket("/ws/{conversation_id}")
async def websocket_endpoint(websocket: WebSocket, conversation_id: int):
    """
    Real-time chat with AI.
    """
    await manager.connect(websocket)
    db = SessionLocal()
    try:
        # Fetch conversation context
        conv = db.query(ChatConversation).filter(ChatConversation.id == conversation_id).first()
        if not conv:
            await manager.send_text("Error: Conversation not found", websocket)
            await websocket.close()
            return
            
        worker = db.query(AIWorker).filter(AIWorker.id == conv.worker_id).first()

        while True:
            data = await websocket.receive_text()
            
            # 1. Save User Message
            user_msg = ChatMessage(
                conversation_id=conversation_id,
                sender_type=MessageSender.USER.value,
                content=data
            )
            db.add(user_msg)
            db.commit()

            # 2. Trigger AI Brain (Simulated)
            # In real system: response = brain_service.think(worker, data)
            ai_response_text = f"[{worker.name}]: I received: '{data}'. Thinking..."
            
            await manager.send_text(ai_response_text, websocket)
            
            # 3. Save AI Message
            ai_msg = ChatMessage(
                conversation_id=conversation_id,
                sender_type=MessageSender.AI_WORKER.value,
                content=ai_response_text
            )
            db.add(ai_msg)
            db.commit()
            
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    finally:
        db.close()
