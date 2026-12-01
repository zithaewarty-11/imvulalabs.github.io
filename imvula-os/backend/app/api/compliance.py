from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.deps import get_current_user
from app.models.compliance import ComplianceControl
from app.models.user import User
from app.schemas.compliance import ControlUpdate, ControlOut

router = APIRouter(prefix="/compliance", tags=["compliance"])

TEMPLATES = {
    "POPIA": [
        ("POPIA-1", "Accountability", "Ensure a designated Information Officer is registered with the Information Regulator."),
        ("POPIA-2", "Processing Limitation", "Ensure personal information is collected directly from the data subject and with consent."),
        ("POPIA-3", "Purpose Specification", "Ensure personal information is collected for a specific, explicitly defined and lawful purpose."),
        ("POPIA-4", "Further Processing Limitation", "Ensure information is not processed for a purpose incompatible with the original purpose."),
        ("POPIA-5", "Information Quality", "Ensure steps are taken to ensure personal information is complete, accurate and updated."),
        ("POPIA-6", "Openness", "Maintain documentation of all processing operations (PAIA manual)."),
        ("POPIA-7", "Security Safeguards", "Implement appropriate, reasonable technical and organisational measures to secure data."),
        ("POPIA-8", "Data Subject Participation", "Establish procedures to allow data subjects to access, correct or delete their data."),
    ],
    "NIST_CSF": [
        ("NIST-ID", "Identify", "Develop organisational understanding to manage cybersecurity risk to systems, people, assets, data, and capabilities."),
        ("NIST-PR", "Protect", "Develop and implement appropriate safeguards to ensure delivery of critical services."),
        ("NIST-DE", "Detect", "Develop and implement appropriate activities to identify the occurrence of a cybersecurity event."),
        ("NIST-RS", "Respond", "Develop and implement appropriate activities to take action regarding a detected cybersecurity incident."),
        ("NIST-RC", "Recover", "Develop and implement appropriate activities to maintain plans for resilience and to restore any capabilities."),
    ],
    "ISO_27001": [
        ("ISO-A.5", "Information Security Policies", "Management direction for information security must be defined, approved, and published."),
        ("ISO-A.6", "Organisation of Information Security", "Information security roles and responsibilities shall be defined and allocated."),
        ("ISO-A.8", "Asset Management", "Information and other assets associated with information processing shall be identified and inventoried."),
        ("ISO-A.9", "Access Control", "Access to information and systems shall be limited to what is necessary (Least Privilege)."),
    ]
}

def seed_framework(db: Session, org_id: int, framework: str):
    if framework not in TEMPLATES: return
    existing = db.query(ComplianceControl).filter(
        ComplianceControl.org_id == org_id,
        ComplianceControl.framework == framework
    ).first()
    if not existing:
        for code, title, desc in TEMPLATES[framework]:
            db.add(ComplianceControl(org_id=org_id, framework=framework, control_code=code, title=title, description=desc))
        db.commit()

@router.get("/{framework}", response_model=list[ControlOut])
def list_controls(framework: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    seed_framework(db, user.org_id, framework)
    return db.query(ComplianceControl).filter(
        ComplianceControl.org_id == user.org_id,
        ComplianceControl.framework == framework
    ).order_by(ComplianceControl.control_code).all()

@router.patch("/controls/{control_id}", response_model=ControlOut)
def update_control(control_id: int, body: ControlUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    ctrl = db.get(ComplianceControl, control_id)
    if not ctrl or ctrl.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Control not found")
    
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(ctrl, k, v)
    db.commit()
    db.refresh(ctrl)
    return ctrl
