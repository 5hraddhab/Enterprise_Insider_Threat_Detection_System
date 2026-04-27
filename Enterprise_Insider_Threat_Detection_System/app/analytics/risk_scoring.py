from __future__ import annotations

import pandas as pd


class RiskScoringEngine:
    weights = {
        "after_hours": 15,
        "bulk_download": 25,
        "restricted_access_flag": 30,
        "usb_usage": 20,
        "unusual_location": 15,
        "failed_logins": 10,
        "zscore_anomaly": 20,
    }

    def score(self, frame: pd.DataFrame) -> pd.DataFrame:
        scored = frame.copy()
        results = scored.apply(self._score_row, axis=1, result_type="expand")
        scored["risk_score"] = results[0].clip(upper=100).astype(int)
        scored["risk_level"] = scored["risk_score"].map(self._level)
        scored["risk_reasons"] = results[1]
        return scored

    def _score_row(self, row: pd.Series) -> tuple[int, list[str]]:
        score = 0
        reasons = []
        if bool(row.get("after_hours")):
            score += self.weights["after_hours"]
            reasons.append("After-hours login")
        if row.get("file_access_count", 0) >= 75 or row.get("file_size", 0) >= 1500:
            score += self.weights["bulk_download"]
            reasons.append("Bulk file access or download volume")
        if bool(row.get("restricted_access_flag")):
            score += self.weights["restricted_access_flag"]
            reasons.append("Restricted file access")
        if bool(row.get("usb_usage")):
            score += self.weights["usb_usage"]
            reasons.append("USB usage")
        if bool(row.get("unusual_location")):
            score += self.weights["unusual_location"]
            reasons.append("Unusual location/IP")
        if row.get("failed_logins", 0) >= 5:
            score += self.weights["failed_logins"]
            reasons.append("Multiple failed logins")
        if max(row.get("file_access_z", 0), row.get("data_usage_z", 0), row.get("login_hour_z", 0)) >= 2.5:
            score += self.weights["zscore_anomaly"]
            reasons.append("Behavioral z-score anomaly")
        return score, reasons or ["No material risk signal"]

    def _level(self, score: int) -> str:
        if score >= 85:
            return "Critical"
        if score >= 60:
            return "High"
        if score >= 30:
            return "Medium"
        return "Low"
