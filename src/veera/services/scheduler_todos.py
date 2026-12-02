"""
Scheduler Todo and Backlog Task Management Mixin.
"""

from __future__ import annotations

from datetime import datetime
import threading
from typing import Any, Dict, List


class TodoMixin:
    """Provides backlog task creation, tracking, and purge operations."""

    todos: List[Dict[str, Any]]
    _data_lock: threading.RLock

    def _save_tasks(self) -> None:
        raise NotImplementedError

    def add_todo(self, task: str, priority: str = "normal") -> str:
        cleaned = task.strip()
        if not cleaned:
            return "Boss, please specify the task description."
        with self._data_lock:
            next_id = max([t.get("id", 0) for t in self.todos], default=0) + 1
            self.todos.append({
                "id": next_id,
                "task": cleaned,
                "priority": priority.lower(),
                "done": False,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            })
            self._save_tasks()
        return f"Added to your todo list, Boss: '{cleaned}'."

    def list_todos(self, show_done: bool = False) -> str:
        with self._data_lock:
            pending = [t for t in self.todos if not t.get("done")]
        if not pending:
            return "Boss, your todo list is completely clear."
        items = [
            f"Task {t['id']}: {t['task']}" + (" (high)" if t.get("priority") == "high" else "")
            for t in pending[:6]
        ]
        return f"Boss, you have {len(pending)} pending task(s): {', '.join(items)}."

    def complete_todo(self, query: str) -> str:
        target = query.strip().lower()
        with self._data_lock:
            matched = None
            if target.isdigit():
                matched = next((t for t in self.todos if t.get("id") == int(target)), None)
            if not matched:
                matched = next((t for t in self.todos if not t.get("done") and target in t.get("task", "").lower()), None)
            if matched:
                matched["done"] = True
                matched["completed_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self._save_tasks()
                return f"Done Boss. Marked task '{matched['task']}' as completed."
        return f"Boss, no pending task was found matching '{query}'."

    def clear_completed_todos(self) -> str:
        with self._data_lock:
            initial = len(self.todos)
            self.todos = [t for t in self.todos if not t.get("done")]
            cleared = initial - len(self.todos)
            self._save_tasks()
        return f"Boss, purged {cleared} completed task(s)."

    def clear_all_todos(self) -> str:
        with self._data_lock:
            count = len(self.todos)
            self.todos.clear()
            self._save_tasks()
        return f"Boss, all {count} task(s) have been deleted from your todo list."
