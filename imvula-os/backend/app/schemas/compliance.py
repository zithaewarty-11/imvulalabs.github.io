from datetime import datetime
from pydantic import BaseModel, Field

class ControlUpdate(BaseModel):
    status: str | None = Field(default=None, pattern="^(not_started|in_progress|compliant|not_applicable)$")
    owner_id: int | None = None
    evidence: str | None = None

class ControlOut(BaseModel):
    id: int
    framework: str
    control_code: str
    title: str
    description: str
    status: str
    owner_id: int | None
    evidence: str
    model_config = {"from_attributes": True}
