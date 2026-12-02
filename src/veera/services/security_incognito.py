"""
Security Forensics Logging, Intrusion Capture, and Incognito Privacy Service.
"""

from __future__ import annotations

from datetime import datetime
import logging
import os
from typing import Dict, List

logger = logging.getLogger("veera.services.security.incognito")


class SecurityIncognitoMixin:
    """Provides intruder audit tracking, evidence capture, and incognito mode."""

    incognito_mode: bool = False
    intruder_logs: List[Dict[str, str]] = []

    def _save_security_state(self) -> None:
        raise NotImplementedError

    def enable_incognito(self) -> str:
        self.incognito_mode = True
        self._save_security_state()
        return "Incognito Mode active, Boss. Conversation history and facts will not be committed to disk."

    def disable_incognito(self) -> str:
        self.incognito_mode = False
        self._save_security_state()
        return "Incognito Mode deactivated, Boss. Standard state persistence resumed."

    def is_incognito_active(self) -> bool:
        return self.incognito_mode

    def log_intruder_event(self, reason: str, command: str = "") -> str:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        evidence_file = ""
        try:
            from veera.services.system_controls import take_screenshot
            take_screenshot()
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            if os.path.isdir(desktop):
                candidates = [
                    os.path.join(desktop, f) for f in os.listdir(desktop)
                    if f.startswith("Veera_Screenshot_") and f.endswith(".png")
                ]
                if candidates:
                    evidence_file = max(candidates, key=os.path.getctime)
        except Exception as err:
            logger.debug("Intruder screenshot capture failed: %s", err)

        self.intruder_logs.append({
            "timestamp": timestamp,
            "reason": reason,
            "command": command.strip()[:100],
            "screenshot": evidence_file,
        })
        if len(self.intruder_logs) > 25:
            self.intruder_logs = self.intruder_logs[-25:]
        self._save_security_state()
        return f"Warning: Security violation recorded at {timestamp}."

    def list_intruder_logs_speech(self) -> str:
        if not self.intruder_logs:
            return "Boss, security log is clean. Zero intrusion anomalies detected."
        count = len(self.intruder_logs)
        latest = self.intruder_logs[-1]
        t = latest.get("timestamp", "recently")
        r = latest.get("reason", "unknown violation")
        return f"Boss, {count} security incident(s) on file. Most recent at {t}: {r}."

    def clear_intruder_logs(self) -> str:
        count = len(self.intruder_logs)
        self.intruder_logs.clear()
        self._save_security_state()
        return f"Boss, cleared {count} security incident record(s)."
