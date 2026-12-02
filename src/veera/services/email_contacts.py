"""
Contacts Directory and Email Configuration Engine.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict, Optional, Tuple

from veera.utils.paths import get_config_path

logger = logging.getLogger("veera.services.email.contacts")


def load_config() -> Dict[str, Any]:
    """Retrieves mail server hostnames, credentials, and port profiles from storage."""
    defaults: Dict[str, Any] = {
        "email_user": "",
        "email_password": "",
        "email_imap_server": "imap.gmail.com",
        "email_smtp_server": "smtp.gmail.com",
        "email_smtp_port": 587,
    }
    config_file = get_config_path("config.json")
    if os.path.isfile(config_file):
        try:
            with open(config_file, "r", encoding="utf-8") as file:
                saved = json.load(file)
                defaults.update({k: saved[k] for k in defaults if k in saved})
        except (OSError, json.JSONDecodeError) as err:
            logger.warning("Failed to parse config.json for email settings: %s", err)
    return defaults


def _get_credentials() -> Tuple[str, str, str, str, int]:
    """Extracts credentials favoring environment variables over on-disk settings."""
    cfg = load_config()
    user = (os.getenv("EMAIL_USER") or cfg.get("email_user", "")).strip()
    pwd = (os.getenv("EMAIL_PASSWORD") or cfg.get("email_password", "")).strip()
    imap_server = str(cfg.get("email_imap_server", "imap.gmail.com")).strip()
    smtp_server = str(cfg.get("email_smtp_server", "smtp.gmail.com")).strip()
    smtp_port = int(cfg.get("email_smtp_port", 587))
    return user, pwd, imap_server, smtp_server, smtp_port


def load_contacts() -> Dict[str, Dict[str, str]]:
    """Loads contact addresses and relational metadata from persistent storage."""
    contacts_file = get_config_path("contacts.json")
    if not os.path.isfile(contacts_file):
        return {}
    try:
        with open(contacts_file, "r", encoding="utf-8") as file:
            return json.load(file)
    except (OSError, json.JSONDecodeError) as err:
        logger.error("Failed to load contacts file '%s': %s", contacts_file, err)
        return {}


def save_contacts(contacts: Dict[str, Dict[str, str]]) -> bool:
    """Commits modified contact records to persistent storage."""
    contacts_file = get_config_path("contacts.json")
    try:
        with open(contacts_file, "w", encoding="utf-8") as file:
            json.dump(contacts, file, indent=2, ensure_ascii=False)
        return True
    except OSError as err:
        logger.error("Failed to serialize contacts to '%s': %s", contacts_file, err)
        return False


def get_contact(query: str) -> Optional[Dict[str, str]]:
    """Performs exact and fuzzy substring matching across the contacts book."""
    contacts = load_contacts()
    target = query.lower().strip()
    if not target:
        return None
    if target in contacts:
        return {"name": target.capitalize(), **contacts[target]}
    for name, data in contacts.items():
        if name.lower() == target or target in name.lower() or name.lower() in target:
            return {"name": name.capitalize(), **data}
    return None


def add_contact(name: str, email_addr: str, phone: str = "", relation: str = "") -> str:
    """Creates or updates a contact entry."""
    name_clean = name.strip().lower()
    email_clean = email_addr.strip().lower()
    if not name_clean or not email_clean:
        return "Boss, please provide both a valid contact name and email address."
    contacts = load_contacts()
    contacts[name_clean] = {
        "email": email_clean,
        "phone": phone.strip(),
        "relation": relation.strip() or "Contact",
    }
    if save_contacts(contacts):
        return f"Boss, contact '{name.capitalize()}' with email {email_clean} has been saved."
    return "Boss, I encountered an error saving the contact record."


def delete_contact(name: str) -> str:
    """Removes a designated contact from storage."""
    name_clean = name.strip().lower()
    contacts = load_contacts()
    match_key = next((k for k in contacts if k.lower() == name_clean), None)
    if not match_key:
        return f"Boss, I couldn't find '{name}' in your contacts book."
    del contacts[match_key]
    save_contacts(contacts)
    return f"Boss, contact '{name.capitalize()}' has been removed from contacts."


def list_contacts_speech() -> str:
    """Constructs a spoken synthesis summary of saved contacts."""
    contacts = load_contacts()
    if not contacts:
        return "Boss, your contact directory is currently empty."
    items = [f"{name.capitalize()} ({data.get('email', '')})" for name, data in contacts.items()]
    return f"Boss, you have {len(contacts)} saved contact(s): {', '.join(items)}."
