from __future__ import annotations

import logging

import pandas as pd


logger = logging.getLogger("insider-threat-alerts")


class AlertService:
    def __init__(self, repository=None) -> None:
        self.repository = repository

    def generate(self, frame: pd.DataFrame) -> list[dict]:
        alerts = []
        candidates = frame[frame["risk_level"].isin(["Medium", "High", "Critical"])]
        for _, row in candidates.iterrows():
            reasons = row.get("risk_reasons") or row.get("anomaly_reasons") or []
            alert = {
                "user_id": row["user_id"],
                "event_type": row["risk_level"],
                "reason": "; ".join(reasons),
                "anomaly_score": float(max(row.get("file_access_z", 0), row.get("data_usage_z", 0), row.get("login_hour_z", 0))),
            }
            alerts.append(alert)
            logger.debug("SOC alert generated: %s", alert)
            if self.repository:
                self.repository.insert_anomaly(**alert)
        return alerts
