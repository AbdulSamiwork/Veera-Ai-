"""
Email Connectivity and Authentication Verifier.

Tests IMAP inbox and SMTP dispatch authentication without modifying inbox states
or sending test messages. Designed for asynchronous execution from the GUI.
"""

from __future__ import annotations

import imaplib
import smtplib
import socket
from typing import Dict, Tuple

TIMEOUT_SECONDS = 6.0


def verify_imap_credentials(
    host: str,
    port: int,
    user: str,
    password: str,
    use_ssl: bool = True,
) -> Tuple[bool, str]:
    """Tests IMAP mailbox authentication non-destructively."""
    if not user.strip() or not password.strip():
        return False, "Email address and password cannot be empty."

    try:
        socket.setdefaulttimeout(TIMEOUT_SECONDS)
        if use_ssl or port == 993:
            mail = imaplib.IMAP4_SSL(host, port)
        else:
            mail = imaplib.IMAP4(host, port)

        mail.login(user.strip(), password.strip())
        mail.select("INBOX", readonly=True)
        _, response = mail.search(None, "UNSEEN")
        unread_count = len(response[0].split()) if response and response[0] else 0
        mail.logout()
        return True, f"Inbox connected! ({unread_count} unread emails)"
    except imaplib.IMAP4.error as err:
        msg = str(err)
        if "AUTHENTICATIONFAILED" in msg.upper() or "INVALID CREDENTIALS" in msg.upper():
            return False, "Auth Failed! If using Gmail, use a 16-letter Google App Password."
        return False, f"IMAP Auth Error: {msg}"
    except Exception as err:
        return False, f"IMAP Connection Failed: {err}"


def verify_smtp_credentials(
    host: str,
    port: int,
    user: str,
    password: str,
) -> Tuple[bool, str]:
    """Tests SMTP dispatch handshake and login authentication."""
    if not user.strip() or not password.strip():
        return False, "Email address and password cannot be empty."

    try:
        socket.setdefaulttimeout(TIMEOUT_SECONDS)
        if port == 465:
            server = smtplib.SMTP_SSL(host, port, timeout=TIMEOUT_SECONDS)
        else:
            server = smtplib.SMTP(host, port, timeout=TIMEOUT_SECONDS)
            server.ehlo()
            if server.has_extn("STARTTLS"):
                server.starttls()
                server.ehlo()

        server.login(user.strip(), password.strip())
        server.quit()
        return True, "SMTP Outgoing Mail connected successfully!"
    except smtplib.SMTPAuthenticationError as err:
        return False, f"SMTP Auth Error: {err.smtp_error.decode('utf-8', errors='ignore') if isinstance(err.smtp_error, bytes) else err.smtp_error}"
    except Exception as err:
        return False, f"SMTP Connection Failed: {err}"


def test_full_email_configuration(settings: Dict[str, str]) -> Tuple[bool, str]:
    """Validates both incoming (IMAP) and outgoing (SMTP) credentials."""
    user = settings.get("email_user", "").strip()
    pwd = settings.get("email_password", "").strip()
    imap_host = settings.get("email_imap_server", "imap.gmail.com").strip()
    smtp_host = settings.get("email_smtp_server", "smtp.gmail.com").strip()
    smtp_port = int(settings.get("email_smtp_port", 587))

    if not user or not pwd:
        return False, "Please enter both Email Address and App Password."

    # Step 1: Verify IMAP
    imap_ok, imap_msg = verify_imap_credentials(
        host=imap_host,
        port=993,
        user=user,
        password=pwd,
        use_ssl=True,
    )
    if not imap_ok:
        return False, f"❌ Incoming Mail (IMAP): {imap_msg}"

    # Step 2: Verify SMTP
    smtp_ok, smtp_msg = verify_smtp_credentials(
        host=smtp_host,
        port=smtp_port,
        user=user,
        password=pwd,
    )
    if not smtp_ok:
        return False, f"❌ Outgoing Mail (SMTP): {smtp_msg}"

    return True, f"✅ Verified! {imap_msg} & SMTP Ready."
