"""
Email Messaging, IMAP Inbox Ingestion, and Contacts Directory Services Facade.

Provides backward-compatible re-exports for contact management and email operations.
"""

from __future__ import annotations

from veera.services.email_contacts import (
    load_config,
    load_contacts,
    save_contacts,
    get_contact,
    add_contact,
    delete_contact,
    list_contacts_speech,
)
from veera.services.email_client import (
    get_unread_count,
    read_unread_emails_speech,
    summarize_inbox,
    send_email,
)

__all__ = [
    "load_config",
    "load_contacts",
    "save_contacts",
    "get_contact",
    "add_contact",
    "delete_contact",
    "list_contacts_speech",
    "get_unread_count",
    "read_unread_emails_speech",
    "summarize_inbox",
    "send_email",
]
