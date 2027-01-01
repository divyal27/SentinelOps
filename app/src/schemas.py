from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Severity = Literal["SEV1", "SEV2", "SEV3", "SEV4"]
IncidentStatus = Literal["open", "investigating", "mitigated", "resolved"]


class IncidentCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    service: str = Field(..., min_length=2, max_length=100)
    severity: Severity = "SEV3"
    summary: str = Field(default="", max_length=2000)


class IncidentUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    severity: Severity | None = None
    status: IncidentStatus | None = None
    summary: str | None = Field(default=None, max_length=2000)


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    service: str
    severity: Severity
    status: IncidentStatus
    summary: str
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None = None


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    env: str
    uptime_seconds: float


class ReadinessResponse(BaseModel):
    status: str
    database: str
