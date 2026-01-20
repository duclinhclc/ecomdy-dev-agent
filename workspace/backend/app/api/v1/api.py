
from fastapi import APIRouter
from app.api.v1.endpoints import auth, connectors, workers, actions, knowledge, chat

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(connectors.router, prefix="/connectors", tags=["connectors"])
api_router.include_router(workers.router, prefix="/workers", tags=["workers"])
api_router.include_router(actions.router, prefix="/actions", tags=["actions"])
api_router.include_router(knowledge.router, prefix="/knowledge", tags=["knowledge"])
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
