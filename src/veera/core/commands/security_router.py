"""
Security and Privacy Access Guard Router.

Enforces PIN challenge verification, incognito mode, and sensitive command auditing.
"""

from __future__ import annotations

import re

from veera.services.security import get_security_manager


def _handle_security_command(text: str) -> tuple[str | None, str]:
    """
    Match security management commands and enforce sensitive command authorization.
    Returns (response_string_or_None, modified_command_text).
    """
    norm = text.lower().strip()
    sec = get_security_manager()

    # PIN Management
    m_set_pin = re.search(r"(?:set\s+(?:security\s+)?pin|pin\s+set\s*karo|mera\s+pin\s+set\s*karo)\s+(\d{4,8})", norm)
    if m_set_pin:
        pin_val = m_set_pin.group(1)
        m_old = re.search(r"(?:old|current|purana)\s*(?:pin)?\s*(\d{4,8})", norm)
        old_pin = m_old.group(1) if m_old else ""
        return sec.set_pin(pin_val, current_pin=old_pin), text

    # Security Mode Toggles
    if re.search(r"\b(?:security\s*(?:mode)?\s*(?:on\s*karo|enable|activate|chalu\s*karo))\b", norm):
        return sec.enable_security_mode(), text

    if re.search(r"\b(?:security\s*(?:mode)?\s*(?:band\s*karo|disable|deactivate|off\s*karo))\b", norm):
        m_pin = re.search(r"(?:pin|code)\s*(\d{4,8})", norm)
        if m_pin:
            return sec.disable_security_mode(m_pin.group(1)), text
        return "Boss, please specify your PIN to disable security mode, for example: 'security mode band karo pin 1234'.", text

    # Incognito / Private Mode
    if re.search(r"\b(?:private\s*mode\s*on|incognito\s*mode\s*on|enable\s*private\s*mode|private\s*mode\s*chalu)\b", norm):
        return sec.enable_incognito(), text

    if re.search(r"\b(?:private\s*mode\s*band|incognito\s*mode\s*off|disable\s*private\s*mode|private\s*mode\s*off)\b", norm):
        return sec.disable_incognito(), text

    # Intruder Logs & Audit
    if re.search(r"\b(?:intruder\s*logs?|security\s*logs?|who\s*tried\s*to\s*access|security\s*incidents?|security\s*audit)\b", norm):
        return sec.list_intruder_logs_speech(), text

    if re.search(r"\b(?:clear\s*(?:intruder|security)\s*logs?|delete\s*(?:intruder|security)\s*logs?)\b", norm):
        return sec.clear_intruder_logs(), text

    if re.search(r"\b(?:security\s*status|security\s*report|security\s*check)\b", norm) and "mode" not in norm:
        return sec.get_security_status_speech(), text

    # Sensitive Operation Interceptor Guard
    if sec.is_security_mode_active() and sec.is_sensitive_command(text):
        m_cmd_pin = re.search(r"\b(?:pin|code)\s*(\d{4,8})\b", norm)
        if m_cmd_pin:
            spoken_pin = m_cmd_pin.group(1)
            if sec.verify_pin(spoken_pin):
                clean_cmd = re.sub(r"\b(?:pin|code)\s*\d{4,8}\b", "", text, flags=re.IGNORECASE).strip()
                return None, clean_cmd
            sec.log_intruder_event("Invalid PIN for sensitive command", command=text)
            return "Access Denied: Incorrect PIN provided. Intruder alert logged.", text
        sec.log_intruder_event("Attempted sensitive command without authorization", command=text)
        return "Security Protocol Active: Boss, please authenticate with your PIN to execute sensitive protocols.", text

    return None, text
