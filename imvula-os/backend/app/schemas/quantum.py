from datetime import datetime

from pydantic import BaseModel, Field


class AssetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    asset_type: str = Field(pattern="^(website|email|server|database|saas_app|other)$")
    criticality: str = Field(default="medium", pattern="^(low|medium|high|critical)$")
    category: str = Field(default="general", max_length=50)
    owner_id: int | None = None
    description: str = ""


class AssetUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    asset_type: str | None = Field(
        default=None, pattern="^(website|email|server|database|saas_app|other)$"
    )
    criticality: str | None = Field(
        default=None, pattern="^(low|medium|high|critical)$"
    )
    category: str | None = Field(default=None, max_length=50)
    owner_id: int | None = None
    description: str | None = None


class AssetOut(BaseModel):
    id: int
    org_id: int
    name: str
    asset_type: str
    criticality: str
    category: str
    owner_id: int | None
    description: str
    model_config = {"from_attributes": True}


class RiskCreate(BaseModel):
    asset_id: int
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    severity: str = Field(default="medium", pattern="^(low|medium|high|critical)$")
    assignee_id: int | None = None
    evidence: str = ""
    remediation_notes: str = ""
    cve_reference: str = ""
    business_impact: str = ""
    remediation_deadline: datetime | None = None


class RiskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = None
    severity: str | None = Field(
        default=None, pattern="^(low|medium|high|critical)$"
    )
    status: str | None = Field(
        default=None, pattern="^(open|in_progress|resolved|accepted)$"
    )
    assignee_id: int | None = None
    evidence: str | None = None
    remediation_notes: str | None = None
    cve_reference: str | None = None
    business_impact: str | None = None
    remediation_deadline: datetime | None = None
    verification_status: str | None = Field(default=None, pattern="^(pending|verified)$")


class RiskOut(BaseModel):
    id: int
    org_id: int
    asset_id: int
    title: str
    description: str
    severity: str
    status: str
    assignee_id: int | None
    evidence: str
    remediation_notes: str
    cve_reference: str
    business_impact: str
    remediation_deadline: datetime | None
    verification_status: str
    model_config = {"from_attributes": True}


class RemediationCreate(BaseModel):
    risk_id: int
    description: str = Field(min_length=1)
    due_date: datetime | None = None


class RemediationUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=1)
    status: str | None = Field(
        default=None, pattern="^(pending|in_progress|done)$"
    )
    due_date: datetime | None = None


class RemediationOut(BaseModel):
    id: int
    org_id: int
    risk_id: int
    description: str
    status: str
    due_date: datetime | None = None
    model_config = {"from_attributes": True}
