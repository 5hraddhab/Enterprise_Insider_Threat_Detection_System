from __future__ import annotations

import random
import time
from datetime import datetime, timedelta
from typing import Iterator

import pandas as pd


class RealTimeLogSimulator:
    def __init__(self, users: list[str] | None = None, seed: int = 42) -> None:
        self.users = users or ["EMP001", "EMP002", "EMP003", "EMP004", "EMP005"]
        random.seed(seed)

    def stream(self, delay_seconds: float = 1.0) -> Iterator[dict]:
        while True:
            now = datetime.now()
            anomalous = random.random() < 0.12
            login = now - timedelta(minutes=random.randint(5, 180))
            yield {
                "user_id": random.choice(self.users),
                "timestamp": now,
                "login_time": login,
                "logout_time": now + timedelta(minutes=random.randint(15, 240)),
                "file_access_count": random.randint(80, 220) if anomalous else random.randint(3, 45),
                "file_size": random.uniform(800, 7000) if anomalous else random.uniform(10, 800),
                "file_type": random.choice(["docx", "xlsx", "pdf", "zip", "sql"]),
                "usb_usage": anomalous and random.random() < 0.65,
                "failed_logins": random.randint(3, 9) if anomalous else random.randint(0, 2),
                "location_ip": random.choice(["10.0.4.22", "10.0.8.13", "203.0.113.91", "198.51.100.77"]),
                "restricted_access_flag": anomalous and random.random() < 0.5,
            }
            time.sleep(delay_seconds)

    def batch(self, count: int = 100) -> pd.DataFrame:
        rows = []
        stream = self.stream(delay_seconds=0)
        for _ in range(count):
            rows.append(next(stream))
        return pd.DataFrame(rows)
