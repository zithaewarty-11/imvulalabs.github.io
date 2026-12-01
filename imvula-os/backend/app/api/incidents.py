from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.audit import record_audit
from app.deps import get_current_user
from app.models.incident import Incident
from app.models.user import User
from app.schemas.incident import IncidentCreate, IncidentUpdate, IncidentOut

router = APIRouter(prefix="/incidents", tags=["incidents"])

@router.post("", response_model=IncidentOut, status_code=201)
def create_incident(body: IncidentCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    inc = Incident(org_id=user.org_id, created_by=user.id, **body.model_dump())
    db.add(inc)
    db.flush()
    record_audit(db, org_id=user.org_id, actor_id=user.id, action="incident.created", target_type="incident", target_id=inc.id, details=body.title)
    db.commit()
    db.refresh(inc)
    return inc

@router.get("", response_model=list[IncidentOut])
def list_incidents(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Incident).filter(Incident.org_id == user.org_id).order_by(Incident.id.desc()).all()

@router.patch("/{incident_id}", response_model=IncidentOut)
def update_incident(incident_id: int, body: IncidentUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    inc = db.get(Incident, incident_id)
    if not inc or inc.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Incident not found")
    
    updates = body.model_dump(exclude_unset=True)
    if updates.get("status") == "resolved" and inc.status != "resolved":
        inc.resolved_at = datetime.utcnow()
        
    for k, v in updates.items():
        setattr(inc, k, v)
        
    record_audit(db, org_id=user.org_id, actor_id=user.id, action="incident.updated", target_type="incident", target_id=inc.id, details=",".join(updates.keys()))
    db.commit()
    db.refresh(inc)
    return inc
