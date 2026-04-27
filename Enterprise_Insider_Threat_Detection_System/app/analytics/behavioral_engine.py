from __future__ import annotations

import numpy as np
import pandas as pd


class BehavioralAnalyticsEngine:
    def __init__(self, z_threshold: float = 2.5) -> None:
        self.z_threshold = z_threshold

    def build_baselines(self, frame: pd.DataFrame) -> pd.DataFrame:
        baseline = frame.groupby("user_id").agg(
            avg_file_access=("file_access_count", "mean"),
            std_file_access=("file_access_count", "std"),
            avg_login_hour=("login_hour", "mean"),
            std_login_hour=("login_hour", "std"),
            avg_data_usage=("file_size", "mean"),
            std_data_usage=("file_size", "std"),
            common_location=("location_ip", lambda s: s.mode().iat[0] if not s.mode().empty else "unknown"),
        )
        return baseline.fillna(0)

    def detect(self, frame: pd.DataFrame, baseline: pd.DataFrame | None = None) -> pd.DataFrame:
        data = frame.copy()
        baseline = baseline if baseline is not None else self.build_baselines(data)
        enriched = data.join(baseline, on="user_id")
        enriched["file_access_z"] = self._z(
            enriched["file_access_count"], enriched["avg_file_access"], enriched["std_file_access"]
        )
        enriched["data_usage_z"] = self._z(
            enriched["file_size"], enriched["avg_data_usage"], enriched["std_data_usage"]
        )
        enriched["login_hour_z"] = self._z(
            enriched["login_hour"], enriched["avg_login_hour"], enriched["std_login_hour"]
        )
        enriched["unusual_location"] = enriched["location_ip"] != enriched["common_location"]
        enriched["anomaly_reasons"] = enriched.apply(self._reasons, axis=1)
        enriched["is_anomaly"] = enriched["anomaly_reasons"].map(bool)
        return enriched

    def _z(self, actual: pd.Series, mean: pd.Series, std: pd.Series) -> pd.Series:
        safe_std = std.replace(0, np.nan)
        return ((actual - mean) / safe_std).replace([np.inf, -np.inf], 0).fillna(0).abs()

    def _reasons(self, row: pd.Series) -> list[str]:
        reasons = []
        if row.file_access_z >= self.z_threshold:
            reasons.append("File access volume deviates from user baseline")
        if row.data_usage_z >= self.z_threshold:
            reasons.append("Data transfer volume deviates from user baseline")
        if row.login_hour_z >= self.z_threshold or row.after_hours:
            reasons.append("Login occurred outside expected working pattern")
        if row.restricted_access_flag:
            reasons.append("Restricted resource access attempted")
        if row.usb_usage:
            reasons.append("USB storage activity observed")
        if row.failed_logins >= 5:
            reasons.append("Elevated failed login count")
        if row.unusual_location:
            reasons.append("Login from unusual network location")
        return reasons
