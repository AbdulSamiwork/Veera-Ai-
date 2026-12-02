"""
Security Access Control, Salted PIN Management, and Sensitive Pattern Detection.
"""

from __future__ import annotations

import hashlib
import logging
import re
import secrets
from typing import List

logger = logging.getLogger("veera.services.security.auth")

SENSITIVE_PATTERNS: List[str] = [
    r"\b(?:shutdown|restart|power\s*off|system\s*band|band\s*karo\s*pc|pc\s*restart)\b",
    r"\b(?:clear\s*all\s*facts|erase\s*memory|delete\s*all\s*facts|sab\s*bhool\s*jao|clear\s*context)\b",
    r"\b(?:send\s+email|email\s+bhejo|email\s+send\s*karo)\b",
    r"\b(?:delete\s*all\s*todos|clear\s*all\s*todos)\b",
]


def hash_pin(pin: str, salt: str) -> str:
    """Computes a salted SHA-256 digest for credential verification."""
    return hashlib.sha256(f"{salt}:{pin}".encode("utf-8")).hexdigest()


def is_sensitive_command(text: str) -> bool:
    """Evaluates whether an instruction matches protected destructive command regexes."""
    normalized = text.lower().strip()
    return any(bool(re.search(pat, normalized)) for pat in SENSITIVE_PATTERNS)


class SecurityAuthMixin:
    """Provides PIN management and sensitive command policy gates."""

    security_mode: bool = False
    pin_hash: str = ""
    pin_salt: str = ""
    failed_attempts: int = 0
    max_failed_attempts: int = 3

    def _save_security_state(self) -> None:
        raise NotImplementedError

    def log_intruder_event(self, reason: str, command: str = "") -> str:
        raise NotImplementedError

    def set_pin(self, new_pin: str, current_pin: str = "") -> str:
        sanitized = re.sub(r"\D", "", new_pin.strip())
        if len(sanitized) < 4:
            return "Boss, security PIN must contain at least 4 numeric digits."
        if self.pin_hash and not self.verify_pin(current_pin):
            self.log_intruder_event("Unauthorized PIN alteration attempt")
            return "Boss, current PIN validation failed. Passcode change rejected."
        salt = secrets.token_hex(8)
        self.pin_salt = salt
        self.pin_hash = hash_pin(sanitized, salt)
        self.failed_attempts = 0
        self._save_security_state()
        return "Security PIN established successfully, Boss. Access controls engaged."

    def verify_pin(self, pin: str) -> bool:
        if not self.pin_hash:
            return True
        sanitized = re.sub(r"\D", "", pin.strip())
        if not sanitized:
            return False
        computed = hash_pin(sanitized, self.pin_salt)
        if computed == self.pin_hash:
            self.failed_attempts = 0
            self._save_security_state()
            return True
        self.failed_attempts += 1
        self._save_security_state()
        return False

    def is_pin_set(self) -> bool:
        return bool(self.pin_hash)

    def enable_security_mode(self, pin: str = "") -> str:
        if not self.pin_hash:
            return "Boss, please configure a security PIN first by stating 'PIN set karo 1234'."
        self.security_mode = True
        self._save_security_state()
        return "Security Protocol Active, Boss. Destructive actions now require PIN authorization."

    def disable_security_mode(self, pin: str) -> str:
        if not self.verify_pin(pin):
            self.log_intruder_event("Failed attempt to disarm security mode", command=f"PIN attempted: {pin}")
            return "Boss, incorrect PIN provided. Security mode remains active."
        self.security_mode = False
        self._save_security_state()
        return "Security Protocol Disengaged, Boss. Standard operating procedure restored."

    def is_security_mode_active(self) -> bool:
        return self.security_mode

    def is_sensitive_command(self, text: str) -> bool:
        return is_sensitive_command(text)

