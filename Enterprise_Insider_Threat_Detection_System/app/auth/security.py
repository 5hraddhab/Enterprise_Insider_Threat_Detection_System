from __future__ import annotations

import hashlib
import hmac
import os


class PasswordService:
    """Password hashing and verification boundary."""

    algorithm = "pbkdf2_sha256"
    iterations = 250_000

    @staticmethod
    def hash_password(password: str) -> str:
        salt = os.urandom(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PasswordService.iterations)
        return f"{PasswordService.algorithm}${PasswordService.iterations}${salt.hex()}${digest.hex()}"

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        algorithm, iterations, salt_hex, digest_hex = password_hash.split("$", 3)
        if algorithm != PasswordService.algorithm:
            return False
        expected = bytes.fromhex(digest_hex)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), int(iterations))
        return hmac.compare_digest(actual, expected)


class AccessPolicy:
    ROLE_PERMISSIONS = {
        "admin": {"view_dashboard", "ingest_logs", "manage_users", "generate_reports"},
        "employee": {"submit_activity"},
    }

    @classmethod
    def can(cls, role: str, permission: str) -> bool:
        return permission in cls.ROLE_PERMISSIONS.get(role, set())
