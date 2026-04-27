from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.database.mysql import MySQLDatabase
from app.database.repository import SecurityRepository
from app.ingestion.loaders import ActivityLoader


def main() -> None:
    repo = SecurityRepository(MySQLDatabase())
    try:
        repo.create_user("admin", "admin123", "admin", "Security Operations")
    except Exception:
        pass
    frame = ActivityLoader().load(PROJECT_ROOT / "data" / "sample_activity_logs.csv")
    inserted = repo.bulk_insert_activity(frame)
    print(f"Seeded {inserted} activity log rows into MySQL.")


if __name__ == "__main__":
    main()
