"""
Multimedia Keystroke Simulation and Date/Time Telemetry.
"""

from __future__ import annotations

import ctypes
import datetime
import webbrowser

VK_MEDIA_PLAY_PAUSE: int = 0xB3
VK_MEDIA_NEXT_TRACK: int = 0xB0
VK_MEDIA_PREV_TRACK: int = 0xB1
VK_MEDIA_STOP: int = 0xB2
KEYEVENTF_EXTENDEDKEY: int = 0x0001
KEYEVENTF_KEYUP: int = 0x0002


def _press_media_key(vk_code: int) -> None:
    ctypes.windll.user32.keybd_event(vk_code, 0, KEYEVENTF_EXTENDEDKEY, 0)
    ctypes.windll.user32.keybd_event(vk_code, 0, KEYEVENTF_EXTENDEDKEY | KEYEVENTF_KEYUP, 0)


def media_play_pause() -> str:
    _press_media_key(VK_MEDIA_PLAY_PAUSE)
    return "Toggled media playback, Boss."


def media_next() -> str:
    _press_media_key(VK_MEDIA_NEXT_TRACK)
    return "Skipping to next track, Boss."


def media_previous() -> str:
    _press_media_key(VK_MEDIA_PREV_TRACK)
    return "Returning to previous track, Boss."


def media_stop() -> str:
    _press_media_key(VK_MEDIA_STOP)
    return "Media stopped, Boss."


def play_on_youtube(query: str) -> str:
    sanitized = query.strip()
    if not sanitized:
        return "Boss, please specify what content to search for on YouTube."
    encoded = sanitized.replace(" ", "+")
    webbrowser.open(f"https://www.youtube.com/results?search_query={encoded}")
    return f"Playing {sanitized} on YouTube, Boss."


def open_youtube() -> str:
    webbrowser.open("https://www.youtube.com")
    return "Opening YouTube, Boss."


def get_current_time() -> str:
    now = datetime.datetime.now()
    hour = now.strftime("%I").lstrip("0")
    minute = now.strftime("%M")
    period = now.strftime("%p").replace("AM", "A M").replace("PM", "P M")
    if minute == "00":
        return f"Boss, it is {hour} o'clock {period}."
    return f"Boss, it is {hour}:{minute} {period}."


def get_current_date() -> str:
    now = datetime.datetime.now()
    day_name = now.strftime("%A")
    month = now.strftime("%B")
    day, year = now.day, now.year
    suffix = "th" if 11 <= day <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(day % 10, "th")
    return f"Boss, today is {day_name}, {month} {day}{suffix}, {year}."


def get_day() -> str:
    return f"Boss, today is {datetime.datetime.now().strftime('%A')}."
