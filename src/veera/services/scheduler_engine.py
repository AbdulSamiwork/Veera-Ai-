"""
Task Scheduler Daemon Engine.

Coordinates background evaluation of persistent reminders, alarms, and backlog tasks.
"""

from __future__ import annotations

from datetime import datetime
import json
import logging
import os
import re
import threading
import time
from typing import Any, Callable, Dict, List, Optional

from veera.services.scheduler_parser import execute_scheduler_cycle
from veera.services.scheduler_todos import TodoMixin
from veera.utils.paths import get_config_path

logger = logging.getLogger("veera.services.scheduler.engine")


class TaskScheduler(TodoMixin):
    """Central scheduler for persistent reminders, recurring alarms, and todo items."""

    _instance: Optional[TaskScheduler] = None
    _init_lock = threading.Lock()

    def __new__(cls, *args: Any, **kwargs: Any) -> TaskScheduler:
        with cls._init_lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self) -> None:
        if getattr(self, "_initialized", False):
            return
        self._initialized = True
        self._data_lock = threading.RLock()
        self.reminders: List[Dict[str, Any]] = []
        self.alarms: List[Dict[str, Any]] = []
        self.todos: List[Dict[str, Any]] = []
        self.scheduled_actions: List[Dict[str, Any]] = []
        self.tasks_file: str = get_config_path("tasks.json")
        self.event_callback: Optional[Callable[[str, str], None]] = None
        self._load_tasks()
        self._running = True
        threading.Thread(target=self._worker_loop, daemon=True, name="SchedulerWorker").start()

    def _load_tasks(self) -> None:
        if os.path.isfile(self.tasks_file):
            try:
                with open(self.tasks_file, "r", encoding="utf-8") as f:
                    p = json.load(f)
                    self.reminders, self.alarms = p.get("reminders", []), p.get("alarms", [])
                    self.todos, self.scheduled_actions = p.get("todos", []), p.get("scheduled_actions", [])
            except Exception as err:
                logger.warning("Could not hydrate tasks: %s", err)

    def _save_tasks(self) -> None:
        try:
            payload = {
                "reminders": self.reminders,
                "alarms": self.alarms,
                "todos": self.todos,
                "scheduled_actions": self.scheduled_actions,
            }
            with open(self.tasks_file, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)
        except OSError as err:
            logger.error("Failed to commit tasks file: %s", err)

    def add_reminder(self, message: str, trigger_dt: datetime) -> str:
        with self._data_lock:
            next_id = max([r.get("id", 0) for r in self.reminders], default=0) + 1
            self.reminders.append({
                "id": next_id,
                "msg": message.strip(),
                "trigger_time": trigger_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "spoken": False,
            })
            self._save_tasks()
        return f"Done Boss, reminder scheduled for {trigger_dt.strftime('%I:%M %p')}: '{message.strip()}'."

    def list_reminders(self) -> str:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._data_lock:
            active = [r for r in self.reminders if not r.get("spoken") and r.get("trigger_time", "") > now_str]
        if not active:
            return "Boss, you have no pending reminders."
        items = [f"at {r.get('trigger_time', '')[11:16]}: {r['msg']}" for r in active[:5]]
        return f"Boss, you have {len(active)} upcoming reminder(s): {', '.join(items)}."

    def clear_reminders(self) -> str:
        with self._data_lock:
            count = len(self.reminders)
            self.reminders.clear()
            self._save_tasks()
        return f"Boss, cleared {count} reminder(s)."

    def add_alarm(self, time_hhmm: str, label: str = "Wake Up", repeat: str = "daily") -> str:
        cleaned = time_hhmm.strip()
        if not re.match(r"^\d{1,2}:\d{2}$", cleaned):
            return "Boss, please specify a valid alarm time (e.g., 07:00 or 19:30)."
        parts = cleaned.split(":")
        formatted = f"{int(parts[0]):02d}:{int(parts[1]):02d}"
        with self._data_lock:
            next_id = max([a.get("id", 0) for a in self.alarms], default=0) + 1
            self.alarms.append({
                "id": next_id,
                "time": formatted,
                "label": label.strip() or "Alarm",
                "repeat": repeat,
                "active": True,
                "last_fired_date": "",
            })
            self._save_tasks()
        return f"Boss, {repeat} alarm set for {formatted} for '{label}'."

    def list_alarms(self) -> str:
        with self._data_lock:
            active = [a for a in self.alarms if a.get("active")]
        if not active:
            return "Boss, you have no active alarms."
        items = [f"{a['time']} ({a.get('label', 'Alarm')})" for a in active]
        return f"Boss, your active alarms are: {', '.join(items)}."

    def clear_alarms(self) -> str:
        with self._data_lock:
            count = len(self.alarms)
            self.alarms.clear()
            self._save_tasks()
        return f"Boss, all {count} alarm(s) have been cleared."

    def schedule_action(self, command_str: str, trigger_dt: datetime) -> str:
        with self._data_lock:
            next_id = max([a.get("id", 0) for a in self.scheduled_actions], default=0) + 1
            self.scheduled_actions.append({
                "id": next_id,
                "command": command_str.strip(),
                "trigger_time": trigger_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "executed": False,
            })
            self._save_tasks()
        return f"Done Boss, protocol '{command_str}' is scheduled for {trigger_dt.strftime('%I:%M %p')}."

    def _worker_loop(self) -> None:
        while self._running:
            try:
                execute_scheduler_cycle(self)
            except Exception as err:
                logger.error("Scheduler daemon loop error: %s", err)
            time.sleep(4)


_global_scheduler: Optional[TaskScheduler] = None


def get_scheduler() -> TaskScheduler:
    """Provides thread-safe access to singleton TaskScheduler instance."""
    global _global_scheduler
    if _global_scheduler is None:
        _global_scheduler = TaskScheduler()
    return _global_scheduler
