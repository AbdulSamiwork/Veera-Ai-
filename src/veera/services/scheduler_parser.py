"""
Natural Language Temporal Expression Parser for Task Scheduler.
"""

from __future__ import annotations

from datetime import datetime, timedelta
import logging
import re
import threading
from typing import Any, Optional

logger = logging.getLogger("veera.services.scheduler.parser")


def _play_alert_sound(frequency: int = 1200, duration_ms: int = 400) -> None:
    """Emits an auditory chime via Windows kernel winsound."""
    try:
        import winsound
        winsound.Beep(frequency, duration_ms)
    except Exception:
        pass


def _speak_notification(text: str) -> None:
    """Dispatches a non-blocking voice alert to the TTS engine."""
    def _run() -> None:
        try:
            from veera.core.audio_engine import speak
            speak(None, text)
        except Exception as err:
            logger.error("Failed executing scheduler TTS alert: %s", err)

    threading.Thread(target=_run, daemon=True).start()


def parse_time_expression(text: str) -> Optional[datetime]:
    """Parses relative or clock time expressions in English, Urdu, and Roman Urdu."""
    normalized = text.lower().strip()
    now = datetime.now()

    sec_match = re.search(r"(\d+)\s*(?:second|sec|seconds)\s*(?:baad|after|later|ke\s*baad)?", normalized)
    if sec_match and any(w in normalized for w in ("baad", "in", "after", "sec")):
        return now + timedelta(seconds=int(sec_match.group(1)))

    min_match = re.search(r"(\d+)\s*(?:minute|min|minutes|mins)\s*(?:baad|after|later|ke\s*baad)?", normalized)
    if min_match:
        return now + timedelta(minutes=int(min_match.group(1)))

    hr_match = re.search(r"(\d+)\s*(?:ghanta|ghante|hour|hours|hrs|hr)\s*(?:baad|after|later|ke\s*baad)?", normalized)
    if hr_match:
        return now + timedelta(hours=int(hr_match.group(1)))

    clock_match = re.search(r"(\d{1,2}):(\d{2})\s*(am|pm)?", normalized)
    if clock_match:
        hour, minute, meridiem = int(clock_match.group(1)), int(clock_match.group(2)), clock_match.group(3)
        if meridiem == "pm" and hour < 12:
            hour += 12
        elif meridiem == "am" and hour == 12:
            hour = 0
        target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        return target if target > now else target + timedelta(days=1)

    baje_match = re.search(r"(?:subah|dopahar|shaam|raat)?\s*(\d{1,2})\s*(?:baje|bajay|o'clock|am|pm)?", normalized)
    if baje_match and any(w in normalized for w in ("baje", "bajay", "am", "pm", "at", "o'clock")):
        hour = int(baje_match.group(1))
        is_morning = "subah" in normalized or "am" in normalized
        is_evening = any(w in normalized for w in ("shaam", "raat", "dopahar", "pm"))
        if is_evening and hour < 12:
            hour += 12
        elif is_morning and hour == 12:
            hour = 0
        elif not is_morning and not is_evening:
            if hour < 12 and now.hour >= hour and (hour + 12) > now.hour:
                hour += 12
        target = now.replace(hour=hour, minute=0, second=0, microsecond=0)
        return target if target > now else target + timedelta(days=1)

    return None


def execute_scheduler_cycle(scheduler: Any) -> None:
    """Executes a single polling evaluation cycle for pending scheduler events."""
    now = datetime.now()
    now_str, today_date, current_hhmm = (
        now.strftime("%Y-%m-%d %H:%M:%S"),
        now.strftime("%Y-%m-%d"),
        now.strftime("%H:%M"),
    )
    with scheduler._data_lock:
        for rem in scheduler.reminders:
            if not rem.get("spoken") and rem.get("trigger_time", "") <= now_str:
                rem["spoken"] = True
                scheduler._save_tasks()
                msg = rem.get("msg", "You have a reminder")
                _play_alert_sound(1200, 500)
                _speak_notification(f"Boss, reminder alert: {msg}.")
                if scheduler.event_callback:
                    scheduler.event_callback("reminder", msg)

        for alarm in scheduler.alarms:
            if (
                alarm.get("active")
                and alarm.get("time") == current_hhmm
                and alarm.get("last_fired_date") != today_date
            ):
                alarm["last_fired_date"] = today_date
                if alarm.get("repeat") == "once":
                    alarm["active"] = False
                scheduler._save_tasks()
                lbl = alarm.get("label", "Wake Up")
                _play_alert_sound(1600, 700)
                _speak_notification(f"Boss, alarm alert: {lbl}!")
                if scheduler.event_callback:
                    scheduler.event_callback("alarm", lbl)

        for act in scheduler.scheduled_actions:
            if not act.get("executed") and act.get("trigger_time", "") <= now_str:
                act["executed"] = True
                scheduler._save_tasks()
                cmd = act.get("command", "")

                def _exec(c=cmd):
                    try:
                        from veera.core.commands import handle_command
                        _speak_notification(f"Boss, scheduled protocol executed: {handle_command(c)}")
                    except Exception as err:
                        logger.error("Failed scheduled action: %s", err)

                threading.Thread(target=_exec, daemon=True).start()
