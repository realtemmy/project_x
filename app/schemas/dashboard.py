from pydantic import BaseModel, ConfigDict
from typing import Dict


class DashboardSummaryResponse(BaseModel):
    total_circulars: int
    status_counts: Dict[str, int]
    sla_breaches: int
    recent_detections: int  # e.g., in the last 7 days

    model_config = ConfigDict(from_attributes=True)
