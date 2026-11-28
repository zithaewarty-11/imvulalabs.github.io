from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.deps import get_current_user
from app.models.user import User
from app.models.quantum import Asset, Risk

router = APIRouter(prefix="/intelligence", tags=["intelligence"])

@router.get("/risk-score")
def get_risk_score(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    # Count assets
    total_assets = db.query(Asset).filter(Asset.org_id == user.org_id).count()
    
    # Count open risks by severity
    risks = db.query(Risk.severity, func.count(Risk.id)).filter(
        Risk.org_id == user.org_id,
        Risk.status.in_(["open", "in_progress"])
    ).group_by(Risk.severity).all()
    
    risk_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    for severity, count in risks:
        if severity in risk_counts:
            risk_counts[severity] = count

    # Calculate Score (Start at 100)
    score = 100
    score -= (risk_counts["critical"] * 15)
    score -= (risk_counts["high"] * 5)
    score -= (risk_counts["medium"] * 1)
    
    # Floor at 0
    score = max(0, score)
    
    # Determine Risk Level
    if score >= 80:
        level = "LOW"
    elif score >= 60:
        level = "MEDIUM"
    elif score >= 40:
        level = "HIGH"
    else:
        level = "CRITICAL"

    return {
        "score": score,
        "level": level,
        "total_assets": total_assets,
        "risk_counts": risk_counts,
        "message": f"Your organisation has {risk_counts['critical']} critical and {risk_counts['high']} high-severity risks currently open."
    }
