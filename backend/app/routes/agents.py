"""
InsightAI Support Agents API
Provides agent directory and workload stats for ticket assignment.
"""
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload
from app.database.session import get_db
from app.models.entities import SupportAgent, User
from app.schemas.all_schemas import AgentOut

router = APIRouter(prefix="/agents", tags=["Support Agents"])

@router.get("", response_model=List[AgentOut])
def list_agents(db: Session = Depends(get_db)):
    agents = db.query(SupportAgent).options(joinedload(SupportAgent.user)).filter(SupportAgent.is_available == True).all()
    res = []
    for a in agents:
        res.append({
            "id": a.id,
            "user_id": a.user_id,
            "full_name": a.user.full_name if a.user else "Unknown",
            "email": a.user.email if a.user else "",
            "department": a.department,
            "tier": a.tier,
            "is_available": a.is_available,
            "active_ticket_count": a.active_ticket_count
        })
    return res
