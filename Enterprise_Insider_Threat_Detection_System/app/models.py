from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ActivityLog:
    user_id: str
    timestamp: datetime
    login_time: datetime
    logout_time: datetime
    file_access_count: int
    file_size: float
    file_type: str
    usb_usage: bool
    failed_logins: int
    location_ip: str
    restricted_access_flag: bool


@dataclass(frozen=True)
class RiskSignal:
    user_id: str
    risk_score: int
    risk_level: str
    reasons: list[str]
