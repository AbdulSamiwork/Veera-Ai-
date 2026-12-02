"""
Email Provider Presets, Portal Links, and Step-by-Step Instructions.
"""

from __future__ import annotations

import json
import os
import webbrowser
from typing import Any, Dict

from veera.utils.paths import get_config_path

PROVIDER_PRESETS: Dict[str, Dict[str, Any]] = {
    "Gmail (Recommended)": {
        "imap_server": "imap.gmail.com",
        "smtp_server": "smtp.gmail.com",
        "smtp_port": 587,
        "portal_url": "https://myaccount.google.com/apppasswords",
        "instructions": (
            "GMAIL SETUP GUIDE:\n"
            "1. Click 'Open Google Portal' below.\n"
            "2. Make sure 2-Step Verification is ON in your Google Account.\n"
            "3. Under 'App Passwords', enter App Name: 'Veera' & click Create.\n"
            "4. Copy the generated 16-character code (e.g. abcd efgh ijkl mnop).\n"
            "5. Paste your full Gmail address and this 16-character password below.\n"
            "6. Click 'Test Connection' to verify!"
        ),
    },
    "Outlook / Hotmail": {
        "imap_server": "outlook.office365.com",
        "smtp_server": "smtp.office365.com",
        "smtp_port": 587,
        "portal_url": "https://account.live.com/proofs/manage/additional",
        "instructions": (
            "OUTLOOK / HOTMAIL SETUP GUIDE:\n"
            "1. Click 'Open Outlook Portal' below.\n"
            "2. Ensure Two-step verification is enabled on your Microsoft account.\n"
            "3. Under 'App passwords', click 'Create a new app password'.\n"
            "4. Copy the password and paste it into the Password field below."
        ),
    },
    "Yahoo Mail": {
        "imap_server": "imap.mail.yahoo.com",
        "smtp_server": "smtp.mail.yahoo.com",
        "smtp_port": 587,
        "portal_url": "https://login.yahoo.com/account/security",
        "instructions": (
            "YAHOO MAIL SETUP GUIDE:\n"
            "1. Click 'Open Yahoo Portal' below.\n"
            "2. Go to Account Security -> Generate app password.\n"
            "3. Name it 'Veera' and copy the generated password code below."
        ),
    },
    "Custom / Work Email": {
        "imap_server": "",
        "smtp_server": "",
        "smtp_port": 587,
        "portal_url": "",
        "instructions": (
            "CUSTOM / WORK EMAIL SETUP:\n"
            "Enter your company or webmail IMAP/SMTP server addresses manually.\n"
            "Standard ports: IMAP 993 (SSL) and SMTP 587 (TLS)."
        ),
    },
}


def open_portal(url: str) -> None:
    """Opens provider security portal in default browser."""
    if url:
        webbrowser.open(url)


def load_email_settings() -> Dict[str, Any]:
    """Loads current email settings from config.json."""
    config_path = get_config_path("config.json")
    defaults = {
        "email_user": "",
        "email_password": "",
        "email_imap_server": "imap.gmail.com",
        "email_smtp_server": "smtp.gmail.com",
        "email_smtp_port": 587,
    }
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for k in defaults:
                    if k in data:
                        defaults[k] = data[k]
        except Exception:
            pass
    return defaults


def save_email_settings(settings: Dict[str, Any]) -> bool:
    """Persists updated email credentials into config.json."""
    config_path = get_config_path("config.json")
    try:
        data: Dict[str, Any] = {}
        if os.path.exists(config_path):
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        data.update(settings)
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return True
    except Exception:
        return False
