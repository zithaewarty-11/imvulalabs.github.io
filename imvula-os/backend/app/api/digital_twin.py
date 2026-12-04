from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.audit import record_audit
from app.core.database import get_db
from app.deps import get_current_user
from app.models.quantum import Asset, Risk
from app.models.relationship import AssetRelationship
from app.models.user import User
from app.schemas.relationship import (
    RelationshipCreate, RelationshipOut, GraphOut, GraphNode, GraphEdge,
)

router = APIRouter(prefix="/digital-twin", tags=["digital-twin"])


def _get_asset_or_404(db: Session, asset_id: int, org_id: int) -> Asset:
    a = db.get(Asset, asset_id)
    if not a or a.org_id != org_id:
        raise HTTPException(status_code=404, detail="Asset not found")
    return a


@router.post("/relationships", response_model=RelationshipOut, status_code=201)
def create_relationship(
    body: RelationshipCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if body.source_asset_id == body.target_asset_id:
        raise HTTPException(status_code=400, detail="An asset cannot be related to itself")
    _get_asset_or_404(db, body.source_asset_id, user.org_id)
    _get_asset_or_404(db, body.target_asset_id, user.org_id)

    existing = db.query(AssetRelationship).filter(
        AssetRelationship.source_asset_id == body.source_asset_id,
        AssetRelationship.target_asset_id == body.target_asset_id,
        AssetRelationship.relationship_type == body.relationship_type,
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="This relationship already exists")

    rel = AssetRelationship(org_id=user.org_id, created_by=user.id, **body.model_dump())
    db.add(rel)
    db.flush()
    record_audit(
        db, org_id=user.org_id, actor_id=user.id,
        action="relationship.created", target_type="relationship",
        target_id=rel.id, details=body.relationship_type,
    )
    db.commit()
    db.refresh(rel)
    return rel


@router.get("/relationships", response_model=list[RelationshipOut])
def list_relationships(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return db.query(AssetRelationship).filter(
        AssetRelationship.org_id == user.org_id
    ).order_by(AssetRelationship.id.desc()).all()


@router.delete("/relationships/{relationship_id}", status_code=204)
def delete_relationship(
    relationship_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    rel = db.get(AssetRelationship, relationship_id)
    if not rel or rel.org_id != user.org_id:
        raise HTTPException(status_code=404, detail="Relationship not found")
    db.delete(rel)
    db.commit()
    return None


@router.get("/graph", response_model=GraphOut)
def get_graph(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Build the asset topology graph for the current organisation.

    All relationships are manually recorded by the user. No automated
    discovery or inference is performed.
    """
    assets = db.query(Asset).filter(Asset.org_id == user.org_id).all()
    relationships = db.query(AssetRelationship).filter(
        AssetRelationship.org_id == user.org_id
    ).all()

    risk_counts = dict(
        db.query(Risk.asset_id, func.count(Risk.id))
        .filter(Risk.org_id == user.org_id, Risk.status.in_(["open", "in_progress"]))
        .group_by(Risk.asset_id)
        .all()
    )

    nodes = [
        GraphNode(
            id=a.id, label=a.name, asset_type=a.asset_type,
            criticality=a.criticality, category=a.category or "general",
            risk_count=risk_counts.get(a.id, 0),
        )
        for a in assets
    ]
    edges = [
        GraphEdge(
            id=r.id, source=r.source_asset_id, target=r.target_asset_id,
            relationship_type=r.relationship_type,
        )
        for r in relationships
    ]
    return GraphOut(nodes=nodes, edges=edges)
