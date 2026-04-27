from __future__ import annotations

import pandas as pd


class IsolationForestThreatModel:
    """Lightweight anomaly model boundary.

    The original Isolation Forest dependency pulls in scipy/sklearn during app
    startup, which can be too heavy for low-memory Windows machines. This
    fallback keeps the ML columns available without blocking the Tkinter UI.
    """

    feature_columns = [
        "file_access_count", "file_size", "failed_logins", "login_hour",
        "session_minutes", "normalized_file_access", "normalized_file_size",
    ]

    def __init__(self, contamination: float = 0.12) -> None:
        self.contamination = contamination

    def fit_predict(self, frame: pd.DataFrame) -> pd.DataFrame:
        data = frame.copy()
        features = data[self.feature_columns]
        anomaly_score = features.abs().mean(axis=1)
        threshold = anomaly_score.quantile(max(0.0, min(1.0, 1 - self.contamination)))
        data["ml_anomaly_score"] = anomaly_score.fillna(0.0)
        data["ml_anomaly"] = data["ml_anomaly_score"] >= threshold
        return data
