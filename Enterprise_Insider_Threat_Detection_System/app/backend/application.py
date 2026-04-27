from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.analytics.pipeline import ThreatDetectionPipeline
from app.auth.user_store import AuthenticatedUser, ConfiguredUserStore
from app.config import settings
from app.reports.report_generator import SecurityReportGenerator


class InsiderThreatBackend:
    """Application service used by the GUI.

    The frontend should call this class instead of importing analytics,
    authentication, or report modules directly.
    """

    def __init__(self) -> None:
        self.pipeline = ThreatDetectionPipeline()
        self.report_generator = SecurityReportGenerator(settings.report_output_dir)
        self.user_store = ConfiguredUserStore()

    def authenticate(self, username: str, password: str) -> AuthenticatedUser | None:
        return self.user_store.authenticate(username.strip(), password)

    def analyze_dataset(self, path: str | Path) -> pd.DataFrame:
        return self.pipeline.run(path)

    def generate_top_risk_report(self, frame: pd.DataFrame) -> Path:
        if frame.empty:
            raise ValueError("No activity data is available for report generation.")
        top = frame.sort_values("risk_score", ascending=False).iloc[0]
        return self.report_generator.generate_user_report(str(top["user_id"]), frame)
