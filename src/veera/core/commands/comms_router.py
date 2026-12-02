"""
Communications, Email, and Task Scheduler Command Router.

Routes email reading/sending, address book contacts, alarms, reminders, and todo list backlogs.
"""

from __future__ import annotations

import re

from veera.services.email_service import (
    get_unread_count, read_unread_emails_speech, summarize_inbox,
    send_email, add_contact, delete_contact, list_contacts_speech,
)
from veera.services.scheduler import get_scheduler, parse_time_expression


def _handle_email_command(text: str) -> str | None:
    """Match email and contact book intents."""
    norm = text.lower().strip()

    # Contacts Management
    if re.search(r"\b(?:contacts?\s*list|meri\s*contacts?|show\s*contacts?|list\s*contacts?|saved\s*contacts?)\b", norm):
        return list_contacts_speech()

    m_add = re.search(r"(?:add|save|naya)?\s*contact\s+(?:add\s*karo\s+|save\s*karo\s+)?(\w+)\s+(?:ki\s+)?email\s+([^\s]+)(?:\s+(?:phone|number)\s+([^\s]+))?", norm)
    if m_add:
        c_name = m_add.group(1).strip()
        c_email = m_add.group(2).strip().replace("at", "@").replace("dot", ".")
        c_phone = m_add.group(3).strip() if m_add.group(3) else ""
        return add_contact(c_name, c_email, c_phone)

    m_del = re.search(r"(?:delete|remove|hatao?)\s+contact\s+(\w+)|contact\s+(?:delete|remove|hatao?)\s*karo\s+(\w+)", norm)
    if m_del:
        return delete_contact(m_del.group(1) or m_del.group(2))

    # Inbox Operations
    if re.search(r"\b(?:inbox\s*summarize|email(?:s)?\s*summar(?:ize|y)|summarize\s*(?:my\s*)?(?:emails?|inbox)|aaj\s*ki\s*emails?\s*summarize)\b", norm):
        return summarize_inbox()

    if re.search(r"\b(?:how\s*many\s*(?:unread\s*)?emails?|kitni\s*(?:unread\s*)?emails?|unread\s*(?:emails?\s*)?count|check\s*unread\s*emails?|koi\s*email\s*aayi\s*hai)\b", norm):
        return get_unread_count()

    if re.search(r"\b(?:read\s*(?:my\s*)?(?:unread\s*)?emails?|emails?\s*(?:parh(?:o|ke\s*sunao)?|sunao|check\s*karo)|inbox\s*(?:parh(?:o|ke\s*sunao)?|sunao|check\s*karo)|check\s*my\s*(?:emails?|inbox))\b", norm) or norm in ("read emails", "check emails", "emails", "inbox", "meri email"):
        return read_unread_emails_speech(count=3)

    # Sending Emails
    m_send1 = re.search(r"(?:send\s+email\s+to|email\s+bhejo\s+to|email\s+send\s+karo\s+to)\s+([^\s]+)\s+subject\s+(.+?)\s+body\s+(.+)", norm)
    if m_send1:
        return send_email(m_send1.group(1).strip(), m_send1.group(2).strip(), m_send1.group(3).strip())

    m_send2 = re.search(r"([^\s]+)\s+ko\s+email\s+(?:bhejo|send\s*karo)\s+subject\s+(.+?)\s+body\s+(.+)", norm)
    if m_send2:
        return send_email(m_send2.group(1).strip(), m_send2.group(2).strip(), m_send2.group(3).strip())

    m_send3 = re.search(r"([^\s]+)\s+ko\s+email\s+(?:bhejo|send\s*karo)\s+(?:ke\s+|that\s+)?(.+)", norm)
    if m_send3:
        return send_email(m_send3.group(1).strip(), "Message from Boss", m_send3.group(2).strip())

    m_send4 = re.search(r"(?:send\s+email\s+to|email\s+send\s+karo\s+to)\s+([^\s]+)\s+(?:that\s+|ke\s+)?(.+)", norm)
    if m_send4:
        return send_email(m_send4.group(1).strip(), "Message from Boss", m_send4.group(2).strip())

    return None


def _handle_scheduler_command(text: str) -> str | None:
    """Match scheduler intents: reminders, alarms, voice todos, and scheduled commands."""
    norm = text.lower().strip()
    sched = get_scheduler()

    # Todos
    if re.search(r"\b(?:todo\s*list|meri\s*todos?|tasks?\s*list|show\s*(?:my\s*)?todos?|what\s*are\s*my\s*tasks?|todo\s*sunao)\b", norm):
        return sched.list_todos()

    m_done = re.search(r"(?:mark\s+task\s+(\w+)\s+(?:as\s+)?done|task\s+(\w+)\s+(?:ko\s+)?complete\s*karo|complete\s+task\s+(\w+)|todo\s+(\w+)\s+(?:ko\s+)?complete\s*karo)", norm)
    if m_done:
        return sched.complete_todo(m_done.group(1) or m_done.group(2) or m_done.group(3) or m_done.group(4))

    if re.search(r"\b(?:clear\s*(?:all\s*)?todos?|todo\s*list\s*clear|clear\s*completed\s*tasks?)\b", norm):
        return sched.clear_completed_todos() if "completed" in norm else sched.clear_all_todos()

    m_add_todo = re.search(r"(?:add\s+todo|todo\s+add(?:\s*karo)?|task\s+add\s*karo|add\s+task)(?:\s*:\s*|\s+)(.+)", norm)
    if m_add_todo:
        prio = "high" if "urgent" in norm or "important" in norm else "normal"
        return sched.add_todo(m_add_todo.group(1).strip(), priority=prio)

    # Alarms
    if re.search(r"\b(?:active\s*alarms?|alarms?\s*(?:list|sunao|batao)|list\s*alarms?|show\s*alarms?)\b", norm):
        return sched.list_alarms()

    if re.search(r"\b(?:clear\s*alarms?|alarms?\s*(?:clear|delete|band\s*karo))\b", norm):
        return sched.clear_alarms()

    if "alarm" in norm:
        m_time = re.search(r"(\d{1,2}):(\d{2})", norm)
        if m_time:
            return sched.add_alarm(f"{int(m_time.group(1)):02d}:{int(m_time.group(2)):02d}", label="Alarm")

        m_hr = re.search(r"(\d{1,2})\s*(?:baje|bajay|am|pm)", norm)
        if m_hr:
            hr = int(m_hr.group(1))
            if ("shaam" in norm or "raat" in norm or "pm" in norm) and hr < 12:
                hr += 12
            return sched.add_alarm(f"{hr:02d}:00", label="Alarm")

    # Reminders
    if re.search(r"\b(?:reminders?\s*(?:sunao|batao|list)|kitne\s*reminders?|show\s*(?:my\s*)?reminders?|list\s*reminders?)\b", norm):
        return sched.list_reminders()

    if re.search(r"\b(?:clear\s*reminders?|reminders?\s*(?:clear|delete)\s*karo)\b", norm):
        return sched.clear_reminders()

    if "reminder" in norm or "yaad dila" in norm or "remind me" in norm:
        target_dt = parse_time_expression(norm)
        if target_dt:
            cleaned = re.sub(r"\b(?:set\s+reminder\s+(?:for|in|to)?|reminder\s+lagao|yaad\s*dila(?:na|o)?|remind\s+me\s+(?:in|to|that)?)\b", "", norm)
            cleaned = re.sub(r"\b(?:\d+\s*(?:minute|min|minutes|ghanta|ghante|hour|hours|sec|second|seconds)\s*(?:baad|after|later)?|\d{1,2}:\d{2}\s*(?:am|pm)?|\d{1,2}\s*(?:baje|bajay|am|pm))\b", "", cleaned)
            cleaned = re.sub(r"\b(?:subah|shaam|raat|dopahar|ke\s*baad|par|ko|to|that|ke)\b", "", cleaned).strip()
            return sched.add_reminder(cleaned if cleaned else "Reminder from Boss", target_dt)

    # Scheduled Actions
    m_sched_act = re.search(r"(\d+\s*(?:minute|min|minutes|ghanta|hour)\s*baad)\s+(pc\s+lock|lock\s+pc|volume\s+mute|sleep\s+pc)", norm)
    if m_sched_act:
        target_dt = parse_time_expression(m_sched_act.group(1))
        if target_dt:
            return sched.schedule_action(m_sched_act.group(2), target_dt)

    return None
