from __future__ import annotations

import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass
class Session:
    token: str
    user_id: int
    role: str
    expires_at: datetime


class SessionManager:
    def __init__(self, ttl_minutes: int = 60) -> None:
        self.ttl_minutes = ttl_minutes
        self._sessions: dict[str, Session] = {}

    def create(self, user_id: int, role: str) -> Session:
        token = secrets.token_urlsafe(32)
        session = Session(
            token=token,
            user_id=user_id,
            role=role,
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=self.ttl_minutes),
        )
        self._sessions[token] = session
        return session

    def validate(self, token: str) -> Session | None:
        session = self._sessions.get(token)
        if not session or session.expires_at < datetime.now(timezone.utc):
            self._sessions.pop(token, None)
            return None
        return session
