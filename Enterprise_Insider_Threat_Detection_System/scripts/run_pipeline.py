from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.analytics.pipeline import ThreatDetectionPipeline


def main() -> None:
    path = PROJECT_ROOT / "data" / "sample_activity_logs.csv"
    frame = ThreatDetectionPipeline().run(path)
    alerts = frame[(frame["is_anomaly"]) | (frame["risk_level"].isin(["High", "Critical"]))]
    print(f"Processed {len(frame)} logs and generated {len(alerts)} alerts.")
    print(frame[["user_id", "timestamp", "risk_score", "risk_level", "risk_reasons"]].tail(10).to_string(index=False))


if __name__ == "__main__":
    main()
