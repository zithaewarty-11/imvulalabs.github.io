from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.deps import get_current_user
from app.models.user import User
from app.models.quantum import Asset
from app.models.threat_intel import ThreatAdvisory
from app.schemas.threat_intel import ThreatAdvisoryOut
from app.services.threat_intel_feed import refresh_advisories

router = APIRouter(prefix="/threat-intel", tags=["threat-intel"])

@router.get("", response_model=list[ThreatAdvisoryOut])
def list_advisories(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(ThreatAdvisory).order_by(ThreatAdvisory.date_added.desc()).limit(200).all()

@router.post("/refresh")
async def refresh(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    result = await refresh_advisories(db)
    return result

@router.get("/match")
def match_against_assets(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Basic keyword matching. Returns 'potential matches' — never 'confirmed'."""
    assets = db.query(Asset).filter(Asset.org_id == user.org_id).all()
    advisories = db.query(ThreatAdvisory).order_by(ThreatAdvisory.date_added.desc()).limit(300).all()

    asset_keywords = []
    for a in assets:
        # Combine name + description + type into searchable text
        text = f"{a.name} {a.description} {a.asset_type}".lower()
        asset_keywords.append({"id": a.id, "name": a.name, "text": text})

    matches = []
    for adv in advisories:
        adv_text = f"{adv.vendor_project} {adv.product} {adv.title}".lower()
        matched = []
        for asset in asset_keywords:
            # Match if vendor/product name appears in asset text
            vendor_hit = adv.vendor_project.lower() in asset["text"]
            product_hit = adv.product.lower() in asset["text"]
            if vendor_hit or product_hit:
                matched.append(asset["name"])
        if matched:
            matches.append({
                "advisory": {
                    "id": adv.id, "cve_id": adv.cve_id, "title": adv.title,
                    "description": adv.description, "severity": adv.severity,
                    "source": adv.source, "vendor_project": adv.vendor_project,
                    "product": adv.product, "date_added": adv.date_added,
                    "due_date": adv.due_date, "url": adv.url,
                },
                "matched_assets": matched,
                "confidence": "potential",
            })
    return matches
