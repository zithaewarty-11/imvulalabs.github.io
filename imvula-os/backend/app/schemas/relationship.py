from datetime import datetime
from pydantic import BaseModel, Field


class RelationshipCreate(BaseModel):
    source_asset_id: int
    target_asset_id: int
    relationship_type: str = Field(
        pattern="^(depends_on|connects_to|hosts|protects|exposes)$"
    )
    description: str = ""


class RelationshipOut(BaseModel):
    id: int
    source_asset_id: int
    target_asset_id: int
    relationship_type: str
    description: str
    created_at: datetime
    model_config = {"from_attributes": True}


class GraphNode(BaseModel):
    id: int
    label: str
    asset_type: str
    criticality: str
    category: str
    risk_count: int


class GraphEdge(BaseModel):
    id: int
    source: int
    target: int
    relationship_type: str


class GraphOut(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
