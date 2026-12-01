from datetime import datetime
from pydantic import BaseModel, Field

class IncidentCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    description: str = ""
    category: str = Field(pattern="^(malware|phishing|unauthorized_access|data_breach|ddos|other)$")
    severity: str = Field(pattern="^(critical|high|medium|low)$")
    assigned_to: int | None = None

class IncidentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = None
    category: str | None = Field(default=None, pattern="^(malware|phishing|unauthorized_access|data_breach|ddos|other)$")
    severity: str | None = Field(default=None, pattern="^(critical|high|medium|low)$")
    status: str | None = Field(default=None, pattern="^(open|investigating|contained|resolved)$")
    assigned_to: int | None = None
    resolution_notes: str | None = None

class IncidentOut(BaseModel):
    id: int
    org_id: int
    title: str
    description: str
    category: str
    severity: str
    status: str
    assigned_to: int | None
    resolution_notes: str
    created_by: int
    created_at: datetime
    resolved_at: datetime | None
    model_config = {"from_attributes": True}
