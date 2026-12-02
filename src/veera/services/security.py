"""
Security Policy, Access Authentication, and Privacy Mode Services.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict, List, Optional

from veera.services.security_auth import (
    SENSITIVE_PATTERNS,
    SecurityAuthMixin,
    hash_pin as _hash_pin,
    is_sensitive_command,
)
from veera.services.security_incognito import SecurityIncognitoMixin
from veera.utils.paths import get_config_path

logger = logging.getLogger("veera.services.security")


class SecurityManager(SecurityAuthMixin, SecurityIncognitoMixin):
    """Central authentication authority, access policy gatekeeper, and privacy guard."""

    _instance: Optional[SecurityManager] = None

    def __new__(cls, *args: Any, **kwargs: Any) -> SecurityManager:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if getattr(self, "_initialized", False):
            return
        self._initialized = True
        self.security_mode: bool = False
        self.incognito_mode: bool = False
        self.pin_hash: str = ""
        self.pin_salt: str = ""
        self.failed_attempts: int = 0
        self.max_failed_attempts: int = 3
        self.intruder_logs: List[Dict[str, str]] = []
        self.security_file: str = get_config_path("security.json")
        self._load_security_state()

    def _load_security_state(self) -> None:
        if not os.path.isfile(self.security_file):
            return
        try:
            with open(self.security_file, "r", encoding="utf-8") as file:
                payload = json.load(file)
                self.security_mode = payload.get("security_mode", False)
                self.incognito_mode = payload.get("incognito_mode", False)
                self.pin_hash = payload.get("pin_hash", "")
                self.pin_salt = payload.get("pin_salt", "")
                self.failed_attempts = payload.get("failed_attempts", 0)
                self.intruder_logs = payload.get("intruder_logs", [])
        except (OSError, json.JSONDecodeError) as err:
            logger.warning("Could not hydrate security state: %s", err)

    def _save_security_state(self) -> None:
        try:
            payload = {
                "security_mode": self.security_mode,
                "incognito_mode": self.incognito_mode,
                "pin_hash": self.pin_hash,
                "pin_salt": self.pin_salt,
                "failed_attempts": self.failed_attempts,
                "intruder_logs": self.intruder_logs,
            }
            with open(self.security_file, "w", encoding="utf-8") as file:
                json.dump(payload, file, indent=2, ensure_ascii=False)
        except OSError as err:
            logger.error("Failed persisting security state: %s", err)

    def get_security_status_speech(self) -> str:
        sec_str = "Active" if self.security_mode else "Disengaged"
        pin_str = "Configured" if self.pin_hash else "Not Set"
        incog_str = "Active" if self.incognito_mode else "Off"
        return (
            f"Security Telemetry Report, Boss: Security Mode is {sec_str}. "
            f"Passcode barrier is {pin_str}. "
            f"Incognito mode is {incog_str}. "
            f"Intruder incident log count is {len(self.intruder_logs)}."
        )


_global_security: Optional[SecurityManager] = None


def get_security_manager() -> SecurityManager:
    """Provides thread-safe access to the singleton SecurityManager instance."""
    global _global_security
    if _global_security is None:
        _global_security = SecurityManager()
    return _global_security


__all__ = [
    "SecurityManager",
    "get_security_manager",
    "is_sensitive_command",
    "SENSITIVE_PATTERNS",
]
