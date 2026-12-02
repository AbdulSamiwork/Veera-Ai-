"""
Timers, Notes, WhatsApp, and Website Shortcuts.
"""

from __future__ import annotations

import datetime
import os
import re
import subprocess
import threading
import time
import webbrowser
from typing import Callable, Dict, List, Optional

_active_timers: List[Dict[str, object]] = []

WEBSITE_REGISTRY: Dict[str, str] = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "github": "https://www.github.com",
    "stackoverflow": "https://stackoverflow.com",
    "chatgpt": "https://chatgpt.com",
    "gmail": "https://mail.google.com",
    "netflix": "https://www.netflix.com",
    "spotify": "https://open.spotify.com",
    "reddit": "https://www.reddit.com",
    "twitter": "https://x.com",
    "linkedin": "https://www.linkedin.com",
    "amazon": "https://www.amazon.com",
    "facebook": "https://www.facebook.com",
    "instagram": "https://www.instagram.com",
    "wikipedia": "https://www.wikipedia.org",
    "whatsapp": "https://web.whatsapp.com",
}


def _timer_worker(seconds: int, label: str) -> None:
    time.sleep(seconds)
    try:
        import winsound
        for _ in range(3):
            winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            time.sleep(0.4)
    except Exception:
        pass
    try:
        from veera.core.audio_engine import speak
        speak(None, f"Boss, your {label} timer has expired.")
    except Exception:
        pass


def set_timer(seconds: int, label: str = "") -> str:
    if seconds <= 0:
        return "Boss, timer duration must exceed zero seconds."
    lbl = label or f"{seconds // 60} minute" if seconds >= 60 else f"{seconds} second"
    thread = threading.Thread(target=_timer_worker, args=(seconds, lbl), daemon=True)
    thread.start()
    _active_timers.append({"thread": thread, "label": lbl, "seconds": seconds, "start": time.time()})
    mins, secs = divmod(seconds, 60)
    str_time = f"{mins} minutes" if mins and not secs else (f"{secs} seconds" if not mins else f"{mins} minutes and {secs} seconds")
    return f"Timer set for {str_time}, Boss."


def parse_timer_duration(text: str) -> Optional[int]:
    norm = text.lower()
    total_seconds = 0
    m_min = re.search(r"(\d+)\s*(?:minute|min|minutes|m\b)", norm)
    if m_min:
        total_seconds += int(m_min.group(1)) * 60
    m_sec = re.search(r"(\d+)\s*(?:second|sec|seconds|s\b)", norm)
    if m_sec:
        total_seconds += int(m_sec.group(1))
    m_hr = re.search(r"(\d+)\s*(?:hour|ghanta|hours|h\b)", norm)
    if m_hr:
        total_seconds += int(m_hr.group(1)) * 3600
    if not total_seconds:
        m_num = re.search(r"(?:timer|alarm)?\s*(\d+)", norm)
        if m_num:
            total_seconds = int(m_num.group(1)) * 60
    return total_seconds if total_seconds > 0 else None


def open_whatsapp() -> str:
    webbrowser.open("https://web.whatsapp.com")
    return "Opening WhatsApp Web, Boss."


def send_whatsapp_message(phone_number: str, message: str) -> str:
    clean_phone = re.sub(r"[^\d+]", "", phone_number)
    if not clean_phone:
        return "Boss, please provide a valid phone number."
    encoded_msg = message.replace(" ", "%20")
    url = f"https://web.whatsapp.com/send?phone={clean_phone}&text={encoded_msg}"
    webbrowser.open(url)
    return f"Opening WhatsApp chat with {clean_phone}, Boss."


def save_note(text: str) -> str:
    cleaned = text.strip()
    if not cleaned:
        return "Boss, cannot save an empty note."
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    notes_file = os.path.join(desktop, "friday_notes.txt")
    ts = datetime.datetime.now().strftime("%Y-%m-%d %I:%M %p")
    entry = f"[{ts}] {cleaned}\n"
    try:
        with open(notes_file, "a", encoding="utf-8") as f:
            f.write(entry)
        try:
            subprocess.Popen(["notepad.exe", notes_file], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
        return "Note saved to your Desktop, Boss."
    except Exception as err:
        return f"Boss, failed to append note: {err}"


def open_website(name_or_url: str) -> Optional[str]:
    raw = name_or_url.strip().lower()
    cleaned = re.sub(r"^(?:open|kholo|chalu karo|visit|go to)\s+", "", raw).strip()
    target_key = cleaned.replace(" ", "").replace(".com", "")
    if target_key in WEBSITE_REGISTRY:
        url = WEBSITE_REGISTRY[target_key]
        webbrowser.open(url)
        return f"Opening {cleaned.title()} for you, Boss."
    if cleaned.startswith("http://") or cleaned.startswith("https://") or ("." in cleaned and " " not in cleaned):
        url = cleaned if cleaned.startswith("http") else f"https://{cleaned}"
        webbrowser.open(url)
        return f"Navigating to {cleaned}, Boss."
    return None
