from __future__ import annotations

import pandas as pd

from app.analytics.risk_scoring import RiskScoringEngine


def test_critical_risk_when_multiple_high_weight_signals_present() -> None:
    frame = pd.DataFrame(
        [{
            "after_hours": True,
            "file_access_count": 120,
            "file_size": 2500,
            "restricted_access_flag": True,
            "usb_usage": True,
            "unusual_location": True,
            "failed_logins": 6,
            "file_access_z": 3.0,
            "data_usage_z": 1.0,
            "login_hour_z": 0.0,
        }]
    )
    scored = RiskScoringEngine().score(frame)
    assert scored.loc[0, "risk_score"] == 100
    assert scored.loc[0, "risk_level"] == "Critical"
