"""
Email Transport, IMAP Inbox Ingestion, and SMTP Dispatch Client.
"""

from __future__ import annotations

import email
from email.header import decode_header
from email.message import EmailMessage
import imaplib
import logging
import re
import smtplib
from typing import Any, Dict, List, Optional

from veera.services.email_contacts import _get_credentials, get_contact

logger = logging.getLogger("veera.services.email.client")


def _decode_mime_words(raw_header: Optional[str]) -> str:
    if not raw_header:
        return ""
    try:
        decoded_fragments = decode_header(raw_header)
        parsed: List[str] = []
        for fragment, encoding in decoded_fragments:
            if isinstance(fragment, bytes):
                parsed.append(fragment.decode(encoding or "utf-8", errors="replace"))
            else:
                parsed.append(str(fragment))
        return "".join(parsed).strip()
    except Exception:
        return str(raw_header)


def _extract_body(msg: Any) -> str:
    body = ""
    try:
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain" and "attachment" not in str(part.get("Content-Disposition", "")):
                    payload = part.get_payload(decode=True)
                    if payload:
                        body = payload.decode(part.get_content_charset() or "utf-8", errors="replace")
                        break
        else:
            payload = msg.get_payload(decode=True)
            if payload:
                body = payload.decode(msg.get_content_charset() or "utf-8", errors="replace")
    except Exception:
        pass
    return re.sub(r"\s+", " ", body).strip()


def _connect_imap() -> Tuple[Optional[imaplib.IMAP4_SSL], str]:
    user, pwd, imap_server, _, _ = _get_credentials()
    if not user or not pwd:
        return None, "Boss, email credentials are not configured in config.json."
    try:
        mail = imaplib.IMAP4_SSL(imap_server)
        mail.login(user, pwd)
        return mail, ""
    except Exception as err:
        return None, f"Boss, failed to connect to email inbox: {err}"


def get_unread_count() -> str:
    """Returns spoken telemetry indicating unread message count."""
    mail, err_msg = _connect_imap()
    if not mail:
        return err_msg
    try:
        mail.select("INBOX", readonly=True)
        _, response = mail.search(None, "UNSEEN")
        unread_ids = response[0].split()
        count = len(unread_ids)
        mail.logout()
        if count == 0:
            return "Boss, your inbox is completely caught up. Zero unread emails."
        return f"Boss, you have {count} unread email(s) waiting in your inbox."
    except Exception as err:
        return f"Boss, failed checking unread emails: {err}"


def read_unread_emails_speech(count: int = 3) -> str:
    """Retrieves and synthesizes the latest unread emails."""
    mail, err_msg = _connect_imap()
    if not mail:
        return err_msg
    try:
        mail.select("INBOX", readonly=True)
        _, response = mail.search(None, "UNSEEN")
        unread_ids = response[0].split()
        if not unread_ids:
            mail.logout()
            return "Boss, you have no unread emails right now."

        target_ids = unread_ids[-count:]
        target_ids.reverse()
        summaries: List[str] = []

        for idx, email_id in enumerate(target_ids, start=1):
            _, data = mail.fetch(email_id, "(RFC822)")
            raw_email = data[0][1]
            msg = email.message_from_bytes(raw_email)
            sender = _decode_mime_words(msg.get("From", "Unknown"))
            subject = _decode_mime_words(msg.get("Subject", "(No Subject)"))
            sender_clean = re.sub(r"<.*?>", "", sender).strip() or sender
            body = _extract_body(msg)
            preview = body[:120].strip() + ("..." if len(body) > 120 else "")
            summaries.append(f"Email {idx}: From {sender_clean}. Subject: '{subject}'. Content preview: {preview}")

        mail.logout()
        return f"Boss, here are your latest {len(target_ids)} unread email(s): " + " ... ".join(summaries)
    except Exception as err:
        return f"Boss, failed retrieving emails: {err}"


def summarize_inbox() -> str:
    """Uses LLM to summarize recent unread messages."""
    mail, err_msg = _connect_imap()
    if not mail:
        return err_msg
    try:
        mail.select("INBOX", readonly=True)
        _, response = mail.search(None, "UNSEEN")
        unread_ids = response[0].split()
        if not unread_ids:
            mail.logout()
            return "Boss, your inbox has zero unread emails to summarize."

        emails_corpus: List[str] = []
        for email_id in unread_ids[-5:]:
            _, data = mail.fetch(email_id, "(RFC822)")
            msg = email.message_from_bytes(data[0][1])
            sender = _decode_mime_words(msg.get("From", "Unknown"))
            subject = _decode_mime_words(msg.get("Subject", "(No Subject)"))
            body = _extract_body(msg)[:200]
            emails_corpus.append(f"From: {sender} | Subject: {subject} | Body: {body}")
        mail.logout()

        from veera.core.brain import ask_brain
        summary = ask_brain(f"Please summarize these recent unread emails concisely in 2 sentences for Boss: {' ; '.join(emails_corpus)}")
        return f"Boss, inbox summary: {summary}"
    except Exception as err:
        return f"Boss, inbox summarization failed: {err}"


def send_email(recipient_query: str, subject: str, body: str) -> str:
    """Dispatches outbound email message via authenticated SMTP."""
    user, pwd, _, smtp_server, smtp_port = _get_credentials()
    if not user or not pwd:
        return "Boss, email credentials are not configured in config.json."

    recipient = recipient_query.strip()
    if "@" not in recipient:
        matched = get_contact(recipient)
        if matched:
            recipient = matched["email"]
        else:
            return f"Boss, I couldn't find a contact named '{recipient_query}'."

    try:
        msg = EmailMessage()
        msg["From"] = user
        msg["To"] = recipient
        msg["Subject"] = subject.strip()
        msg.set_content(body.strip())

        server = smtplib.SMTP(smtp_server, smtp_port, timeout=12)
        server.starttls()
        server.login(user, pwd)
        server.send_message(msg)
        server.quit()
        return f"Done Boss, email dispatched successfully to {recipient}."
    except Exception as err:
        return f"Boss, email dispatch failed: {err}"
