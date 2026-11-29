from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class HealthCheckResponse(BaseModel):
    status: str = Field(..., json_schema_extra={"example": "healthy"})
    timestamp: datetime
    version: str
    environment: str
    database: Dict[str, Any]
    services: Dict[str, str]
    uptime_seconds: Optional[float] = None
