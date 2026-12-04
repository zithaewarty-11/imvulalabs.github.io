from datetime import datetime
from pydantic import BaseModel

class ThreatAdvisoryOut(BaseModel):
    id: int
    cve_id: str
    title: str
    description: str
    severity: str
    source: str
    vendor_project: str
    product: str
    date_added: str
    due_date: str
    url: str
    model_config = {"from_attributes": True}

class ThreatMatchOut(BaseModel):
    advisory: ThreatAdvisoryOut
    matched_assets: list[str]
    confidence: str
