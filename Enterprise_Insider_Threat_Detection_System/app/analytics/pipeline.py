from __future__ import annotations

from pathlib import Path

import pandas as pd

from app.alerts.alert_service import AlertService
from app.analytics.behavioral_engine import BehavioralAnalyticsEngine
from app.analytics.ml_model import IsolationForestThreatModel
from app.analytics.preprocessing import ActivityPreprocessor
from app.analytics.risk_scoring import RiskScoringEngine
from app.ingestion.loaders import ActivityLoader


class ThreatDetectionPipeline:
    """End-to-end activity ingestion, enrichment, anomaly detection, and scoring."""

    def __init__(self, alert_service: AlertService | None = None) -> None:
        self.loader = ActivityLoader()
        self.preprocessor = ActivityPreprocessor()
        self.behavioral_engine = BehavioralAnalyticsEngine()
        self.ml_model = IsolationForestThreatModel()
        self.risk_scoring = RiskScoringEngine()
        self.alert_service = alert_service or AlertService()

    def run(self, path: str | Path) -> pd.DataFrame:
        raw = self.loader.load(path)
        return self.run_frame(raw)

    def run_frame(self, frame: pd.DataFrame) -> pd.DataFrame:
        processed = self.preprocessor.transform(frame)
        detected = self.behavioral_engine.detect(processed)
        ml_scored = self.ml_model.fit_predict(detected)
        scored = self.risk_scoring.score(ml_scored)
        self.alert_service.generate(scored)
        return scored
