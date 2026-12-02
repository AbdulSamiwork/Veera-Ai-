"""
Sub-Millisecond Fast Keyword Intent Router.

Evaluates high-frequency commands (YouTube, Volume, Screen Capture, System Lock,
Quick Mail, Apps, Time, Date, and Hardware) through deterministic regex maps before falling back.
"""

from __future__ import annotations

import datetime
import os
import re
import urllib.parse
import webbrowser
from typing import Optional, Tuple

RE_YOUTUBE = re.compile(
    r"^(?:open\s+)?(?:youtube|یوٹیوب|یوتوب)(?:\s+(?:pe|par|me|chalao|kholo))?$",
    re.IGNORECASE,
)
RE_YT_SEARCH = re.compile(
    r"^(?:play|chalao|search)\s+(.+?)\s+(?:on|pe|par)\s+(?:youtube|یوٹیوب|یوتوب)$",
    re.IGNORECASE,
)
RE_YT_SEARCH_UR = re.compile(
    r"^(?:youtube|یوٹیوب|یوتوب)\s+(?:pe|par)\s+(.+?)\s+(?:chalao|lagao|dhundo)$",
    re.IGNORECASE,
)
RE_LOCK = re.compile(
    r"\b(?:lock\s*(?:the\s*|my\s*)?(?:screen|pc|computer|system|laptop)|(?:screen|pc|computer|system|laptop)\s*lock|^lock$|^lock\s+(?:karo|kardo|kar\s*do)|اسکرین\s*لاک|سکرین\s*لاک|لاک)\b",
    re.IGNORECASE,
)
RE_SCREENSHOT = re.compile(
    r"\b(?:screenshot|screen\s*shot|screen\s*capture|capture\s*screen|snap|ss\s*lo|ss\s*le|اسکرین\s*شاٹ)\b",
    re.IGNORECASE,
)
RE_TIME = re.compile(
    r"\b(?:what(?:\s*is)?\s*the\s*time|current\s*time|time\s*kya\s*(?:hai|hua)|kya\s*waqt\s*hai|^time$|^waqt$)\b",
    re.IGNORECASE,
)
RE_DATE = re.compile(
    r"\b(?:what(?:\s*is)?\s*the\s*date|today(?:\s*'?s)?\s*date|date\s*kya\s*hai|aaj\s*(?:ki\s*)?tareekh\s*(?:kya\s*hai)?|^date$|^tareekh$)\b",
    re.IGNORECASE,
)
RE_BATTERY = re.compile(
    r"\b(?:battery|charge|charging|kitni\s*battery|battery\s*status|power\s*status)\b",
    re.IGNORECASE,
)


def try_fast_route(text: str) -> Tuple[bool, Optional[str]]:
    """Evaluates text against deterministic instant execution rules without requiring AI keys."""
    t = text.strip()
    t_lower = t.lower()

    # 1. YouTube direct navigation & search
    if RE_YOUTUBE.match(t_lower) or t in ("یوتوب", "یوٹیوب"):
        webbrowser.open("https://www.youtube.com")
        return True, "Boss, opening YouTube for you right now."

    m_yt = RE_YT_SEARCH.match(t_lower)
    if m_yt:
        q = m_yt.group(1).strip()
        webbrowser.open(f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(q)}")
        return True, f"Boss, searching YouTube for '{q}'."

    m_yt_ur = RE_YT_SEARCH_UR.match(t)
    if m_yt_ur:
        q = m_yt_ur.group(1).strip()
        webbrowser.open(f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(q)}")
        return True, f"Boss, YouTube pe '{q}' search kar diya hai."

    # 2. Workstation Security Lock (Native Win32, zero AI key needed)
    if RE_LOCK.search(t_lower) or t in ("لاک", "اسکرین لاک", "سکرین لاک", "lock", "pc lock", "lock pc"):
        from veera.services.system_controls import lock_pc
        return True, lock_pc()

    # 3. Screenshot Capture
    if RE_SCREENSHOT.search(t_lower):
        from veera.services.system_controls import take_screenshot
        return True, take_screenshot()

    # 4. Instant Volume & Audio Control
    if any(k in t_lower for k in ("volume up", "sound up", "awaz barhao", "awaz zyada", "volume barhao", "volume high")):
        from veera.services.system_controls import volume_up
        return True, volume_up()

    if any(k in t_lower for k in ("volume down", "sound down", "awaz kam", "volume kam karo", "volume low")):
        from veera.services.system_controls import volume_down
        return True, volume_down()

    if any(k in t_lower for k in ("mute", "unmute", "awaz band", "silent mode", "chup ho jao")):
        from veera.services.system_controls import mute_volume
        return True, mute_volume()

    # 5. Quick Time & Date
    if RE_TIME.search(t_lower):
        return True, f"Boss, current time is {datetime.datetime.now().strftime('%I:%M %p')}."
    if RE_DATE.search(t_lower):
        return True, f"Boss, today's date is {datetime.datetime.now().strftime('%A, %B %d, %Y')}."

    # 6. Battery Status
    if RE_BATTERY.search(t_lower):
        from veera.services.system_controls import get_battery_status
        return True, get_battery_status()

    # 7. Common Windows Utility Apps
    app_shortcuts = {
        "calculator": "calc.exe", "calc": "calc.exe",
        "notepad": "notepad.exe", "notes": "notepad.exe",
        "task manager": "taskmgr.exe", "taskmgr": "taskmgr.exe",
        "cmd": "cmd.exe", "terminal": "wt.exe",
        "explorer": "explorer.exe", "my computer": "explorer.exe",
    }
    for app_name, app_cmd in app_shortcuts.items():
        if t_lower in (app_name, f"open {app_name}", f"launch {app_name}", f"{app_name} kholo"):
            os.system(f"start {app_cmd}")
            return True, f"Boss, launching {app_name.title()}."

    # 8. Quick Mail Check
    if any(k in t_lower for k in ("check emails", "kitni unread emails hain", "unread emails", "check mail", "emails")):
        from veera.services.email_client import get_unread_count
        return True, get_unread_count()

    return False, None
