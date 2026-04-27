from __future__ import annotations

from dataclasses import dataclass

from app.auth.security import PasswordService
from app.config import settings


@dataclass(frozen=True)
class AuthenticatedUser:
    username: str
    role: str
    display_name: str


class ConfiguredUserStore:
    """Config-backed user provider for local desktop deployments."""

    def __init__(self) -> None:
        self.username = settings.admin_username
        self.role = "admin"
        self.display_name = f"{settings.admin_username} / {settings.analyst_role_label}"
        self.password_hash = settings.admin_password_hash or PasswordService.hash_password(settings.admin_password)

    def authenticate(self, username: str, password: str) -> AuthenticatedUser | None:
        if username != self.username:
            return None
        if not PasswordService.verify_password(password, self.password_hash):
            return None
        return AuthenticatedUser(username=self.username, role=self.role, display_name=self.display_name)
