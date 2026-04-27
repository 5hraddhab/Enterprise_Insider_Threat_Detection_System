from __future__ import annotations

from typing import Any

import pandas as pd

from app.auth.security import PasswordService
from app.database.mysql import MySQLDatabase


class SecurityRepository:
    def __init__(self, db: MySQLDatabase) -> None:
        self.db = db

    def create_user(self, username: str, password: str, role: str, department: str) -> int:
        password_hash = PasswordService.hash_password(password)
        query = """
            INSERT INTO users (username, password_hash, role, department)
            VALUES (%s, %s, %s, %s)
        """
        with self.db.connection() as conn:
            cur = conn.cursor()
            cur.execute(query, (username, password_hash, role, department))
            return int(cur.lastrowid)

    def get_user_by_username(self, username: str) -> dict[str, Any] | None:
        query = "SELECT id, username, password_hash, role, department FROM users WHERE username=%s"
        with self.db.connection() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute(query, (username,))
            return cur.fetchone()

    def bulk_insert_activity(self, frame: pd.DataFrame) -> int:
        columns = [
            "user_id", "timestamp", "login_time", "logout_time", "file_access_count",
            "file_size", "file_type", "usb_usage", "failed_logins", "location_ip",
            "restricted_access_flag",
        ]
        records = [tuple(row[col] for col in columns) for _, row in frame.iterrows()]
        query = f"""
            INSERT INTO activity_logs ({", ".join(columns)})
            VALUES ({", ".join(["%s"] * len(columns))})
        """
        with self.db.connection() as conn:
            cur = conn.cursor()
            cur.executemany(query, records)
            return cur.rowcount

    def insert_anomaly(self, user_id: str, event_type: str, reason: str, score: float) -> None:
        query = """
            INSERT INTO anomaly_events (user_id, event_type, reason, anomaly_score)
            VALUES (%s, %s, %s, %s)
        """
        with self.db.connection() as conn:
            conn.cursor().execute(query, (user_id, event_type, reason, score))

    def insert_risk_score(self, user_id: str, score: int, level: str, reasons: list[str]) -> None:
        query = """
            INSERT INTO risk_scores (user_id, risk_score, risk_level, reasons)
            VALUES (%s, %s, %s, %s)
        """
        with self.db.connection() as conn:
            conn.cursor().execute(query, (user_id, score, level, "; ".join(reasons)))

    def recent_alerts(self, limit: int = 50) -> pd.DataFrame:
        query = """
            SELECT user_id, event_type, reason, anomaly_score, created_at
            FROM anomaly_events
            ORDER BY created_at DESC
            LIMIT %s
        """
        with self.db.connection() as conn:
            return pd.read_sql(query, conn, params=(limit,))
