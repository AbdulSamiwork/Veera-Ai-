"""
Task Scheduling, Chrono-Alarm, and Task Backlog Facade.

Provides backward-compatible re-exports for the TaskScheduler engine and time expression parser.
"""

from __future__ import annotations

from veera.services.scheduler_parser import (
    parse_time_expression,
    _play_alert_sound,
    _speak_notification,
)
from veera.services.scheduler_engine import (
    TaskScheduler,
    get_scheduler,
)

__all__ = [
    "TaskScheduler",
    "get_scheduler",
    "parse_time_expression",
    "_play_alert_sound",
    "_speak_notification",
]
