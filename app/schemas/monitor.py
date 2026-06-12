from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional


class MonitorStatusResponse(BaseModel):
    is_running: bool
    last_run_time: Optional[datetime]
    last_run_status: Optional[str]
    last_run_records_detected: int = 0
    last_run_errors: Optional[str]
    next_scheduled_run: Optional[datetime]

    model_config = ConfigDict(from_attributes=True)
