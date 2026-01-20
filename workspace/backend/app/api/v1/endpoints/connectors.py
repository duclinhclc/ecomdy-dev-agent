
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api import deps
from app.models.connector import Connector
from app.models.auth import User
from app.schemas.connector import Connector as ConnectorSchema, ConnectorCreate, ConnectorOAuthUrl

router = APIRouter()

@router.get("/", response_model=List[ConnectorSchema])
def read_connectors(
    db: Session = Depends(deps.get_db),
    current_user: User = Depends(deps.get_current_active_user),
    skip: int = 0,
    limit: int = 100,
) -> Any:
    """
    Retrieve connectors for current tenant.
    """
    connectors = db.query(Connector).filter(
        Connector.tenant_id == current_user.tenant_id
    ).offset(skip).limit(limit).all()
    return connectors

@router.post("/", response_model=ConnectorSchema)
def create_connector(
    *,
    db: Session = Depends(deps.get_db),
    connector_in: ConnectorCreate,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Create new connector manually (or via OAuth callback later).
    """
    connector = Connector(
        **connector_in.dict(),
        tenant_id=current_user.tenant_id
    )
    db.add(connector)
    db.commit()
    db.refresh(connector)
    return connector

@router.get("/{platform}/connect", response_model=ConnectorOAuthUrl)
def get_oauth_url(
    platform: str,
    current_user: User = Depends(deps.get_current_active_user),
) -> Any:
    """
    Get OAuth URL for a platform (e.g., Tikok).
    """
    # Placeholder for actual OAuth logic
    if platform == "tiktok":
        return {"url": "https://www.tiktok.com/v2/auth/authorize/..."}
    elif platform == "shopify":
        return {"url": "https://shopify.com/oauth/..."}
    
    raise HTTPException(status_code=400, detail="Unsupported platform")
