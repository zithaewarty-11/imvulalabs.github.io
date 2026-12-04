from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.deps import get_current_user
from app.models.user import User
from app.models.quantum import Asset, Risk
from app.models.incident import Incident
from app.models.compliance import ComplianceControl

router = APIRouter(prefix="/intelligence-engine", tags=["intelligence-engine"])

@router.get("/insights")
def get_insights(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Rules-based analysis of historical platform data. All insights are explainable."""
    insights = []
    now = datetime.utcnow()

    # ── 1. Recurring vulnerability patterns ──
    # Group open risks by severity × asset_type, flag if any category has 3+
    risk_by_type = (
        db.query(Asset.asset_type, Risk.severity, func.count(Risk.id))
        .join(Risk, Risk.asset_id == Asset.id)
        .filter(Risk.org_id == user.org_id, Risk.status.in_(["open", "in_progress"]))
        .group_by(Asset.asset_type, Risk.severity)
        .all()
    )
    for asset_type, severity, count in risk_by_type:
        if count >= 3 and severity in ("critical", "high"):
            insights.append({
                "category": "recurring_pattern",
                "severity": "high" if severity == "critical" else "medium",
                "title": f"{count} open {severity} risks on '{asset_type}' assets",
                "explanation": f"Your organisation has {count} open {severity}-severity risks on assets of type '{asset_type}'. This pattern suggests either a systemic weakness in how {asset_type} assets are configured, or a gap in your patching process for this asset class.",
                "recommendation": f"Prioritise a focused remediation sprint on '{asset_type}' assets. Consider a dedicated assessment to identify the root cause.",
                "data_points": {"asset_type": asset_type, "severity": severity, "count": count}
            })

    # ── 2. Overdue remediation ──
    overdue = db.query(Risk).filter(
        Risk.org_id == user.org_id,
        Risk.remediation_deadline != None,
        Risk.remediation_deadline < now,
        Risk.status.in_(["open", "in_progress"])
    ).all()
    if overdue:
        insights.append({
            "category": "overdue_remediation",
            "severity": "critical" if len(overdue) >= 3 else "high",
            "title": f"{len(overdue)} overdue remediation{'s' if len(overdue) != 1 else ''}",
            "explanation": f"{len(overdue)} risk{'s have' if len(overdue) != 1 else ' has'} passed the assigned remediation deadline but are still open or in progress. This represents material risk that has been flagged for action but not acted upon.",
            "recommendation": "Review the overdue items immediately. Reassign to an available team member or escalate to management if capacity is the constraint.",
            "data_points": {"count": len(overdue), "risk_ids": [r.id for r in overdue[:10]]}
        })

    # ── 3. Remediation velocity ──
    # Count risks resolved in last 30 days vs. opened in last 30 days
    thirty_ago = now - timedelta(days=30)
    opened_recent = db.query(func.count(Risk.id)).filter(
        Risk.org_id == user.org_id,
        Risk.created_at >= thirty_ago
    ).scalar()
    resolved_recent = db.query(func.count(Risk.id)).filter(
        Risk.org_id == user.org_id,
        Risk.status == "resolved",
        Risk.updated_at >= thirty_ago
    ).scalar()
    if opened_recent > 0:
        ratio = resolved_recent / opened_recent if opened_recent else 0
        if ratio < 0.5:
            insights.append({
                "category": "slow_remediation",
                "severity": "medium",
                "title": f"Remediation velocity is below intake ({resolved_recent} closed vs {opened_recent} opened in 30 days)",
                "explanation": f"In the last 30 days, {opened_recent} risks were opened but only {resolved_recent} were closed. The ratio of {round(ratio*100)}% indicates risk is accumulating faster than it's being remediated.",
                "recommendation": "Consider dedicating weekly time blocks to remediation, or adding a team member with security responsibilities to help close the backlog.",
                "data_points": {"opened_30d": opened_recent, "resolved_30d": resolved_recent, "ratio_pct": round(ratio * 100)}
            })

    # ── 4. Asset coverage gap ──
    total_assets = db.query(Asset).filter(Asset.org_id == user.org_id).count()
    if total_assets >= 3:
        assets_with_risks = (
            db.query(func.count(func.distinct(Risk.asset_id)))
            .filter(Risk.org_id == user.org_id)
            .scalar()
        )
        coverage = (assets_with_risks / total_assets * 100) if total_assets else 0
        if coverage < 50:
            insights.append({
                "category": "asset_coverage",
                "severity": "medium",
                "title": f"{total_assets - assets_with_risks} of {total_assets} assets have no recorded risks",
                "explanation": f"Only {assets_with_risks} of {total_assets} registered assets have any risks recorded against them. While this could mean those assets are genuinely secure, it more commonly indicates they haven't been assessed.",
                "recommendation": "Schedule security assessments for the unassessed assets. Even a basic configuration review will reveal risks that manual tracking missed.",
                "data_points": {"total_assets": total_assets, "assets_with_risks": assets_with_risks, "coverage_pct": round(coverage)}
            })

    # ── 5. Incident clusters ──
    incident_categories = (
        db.query(Incident.category, func.count(Incident.id))
        .filter(Incident.org_id == user.org_id)
        .group_by(Incident.category)
        .all()
    )
    for cat, count in incident_categories:
        if count >= 2:
            insights.append({
                "category": "incident_pattern",
                "severity": "high",
                "title": f"Repeated '{cat}' incidents ({count} recorded)",
                "explanation": f"You have recorded {count} incidents of category '{cat}'. When the same type of incident recurs, it usually indicates a control gap rather than bad luck.",
                "recommendation": f"Investigate the root cause of your '{cat}' incidents. Consider a policy change, additional training, or a technical control that specifically addresses this threat vector.",
                "data_points": {"category": cat, "count": count}
            })

    # ── 6. Compliance readiness signals ──
    not_started = db.query(func.count(ComplianceControl.id)).filter(
        ComplianceControl.org_id == user.org_id,
        ComplianceControl.status == "not_started"
    ).scalar()
    compliant = db.query(func.count(ComplianceControl.id)).filter(
        ComplianceControl.org_id == user.org_id,
        ComplianceControl.status == "compliant"
    ).scalar()
    total_controls = not_started + compliant
    if total_controls >= 5 and not_started > compliant:
        insights.append({
            "category": "compliance_gap",
            "severity": "medium",
            "title": f"{not_started} compliance controls not yet started ({compliant} compliant)",
            "explanation": f"Of {total_controls} tracked compliance controls, {not_started} have not been started while only {compliant} are marked compliant. This creates risk during audits and may indicate that compliance work is not yet a priority.",
            "recommendation": "Assign owners to the 'not started' controls. Even marking a control as 'in progress' with a target date is more useful than leaving it unassigned.",
            "data_points": {"not_started": not_started, "compliant": compliant, "total": total_controls}
        })

    # ── 7. Positive signal (if none of the above) ──
    if len(insights) == 0:
        insights.append({
            "category": "healthy_posture",
            "severity": "info",
            "title": "No systemic patterns detected",
            "explanation": "Based on the data recorded in your organisation, no recurring vulnerability patterns, overdue remediation, or compliance gaps have been identified. This is a positive indicator of mature security operations.",
            "recommendation": "Continue your current practices. Consider registering more assets or running additional assessments to maintain visibility as your environment grows.",
            "data_points": {}
        })

    return {
        "generated_at": now.isoformat(),
        "total_insights": len(insights),
        "critical_insights": len([i for i in insights if i["severity"] == "critical"]),
        "insights": insights,
    }
