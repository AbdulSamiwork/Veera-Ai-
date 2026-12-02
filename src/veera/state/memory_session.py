"""
Volatile Session Dialogue History and LLM Context Preparation.
"""

from __future__ import annotations

from datetime import datetime
import logging
from typing import Dict, List, Optional

logger = logging.getLogger("veera.memory.session")


class SessionMemoryMixin:
    """Manages active dialogue turns and context window formatting."""

    enabled: bool = True
    max_history: int = 20
    session_history: List[Dict[str, str]] = []
    persistent_facts: Dict[str, str] = {}

    def add_exchange(self, user_msg: str, assistant_msg: str) -> None:
        """Appends a bidirectional dialogue pair to the session history."""
        if not self.enabled:
            return
        try:
            from veera.services.security import get_security_manager
            if get_security_manager().is_incognito_active():
                return
        except Exception:
            pass

        timestamp = datetime.now().strftime("%H:%M:%S")
        self.session_history.append({"role": "user", "content": user_msg, "time": timestamp})
        self.session_history.append({"role": "assistant", "content": assistant_msg, "time": timestamp})

        max_entries = self.max_history * 2
        if len(self.session_history) > max_entries:
            self.session_history = self.session_history[-max_entries:]

    def get_last_response(self) -> Optional[str]:
        for entry in reversed(self.session_history):
            if entry.get("role") == "assistant":
                return entry.get("content")
        return None

    def get_last_user_message(self) -> Optional[str]:
        for entry in reversed(self.session_history):
            if entry.get("role") == "user":
                return entry.get("content")
        return None

    def get_history_count(self) -> int:
        return len(self.session_history) // 2

    def clear_session(self) -> None:
        self.session_history.clear()

    def get_context_for_llm(self, current_query: str, max_turns: int = 8) -> str:
        """Constructs a structured prompt context block incorporating profile facts and history."""
        if not self.enabled:
            return current_query

        sections: List[str] = []
        if self.persistent_facts:
            facts_str = ", ".join(f"{k}: {v}" for k, v in self.persistent_facts.items())
            sections.append(f"[User Profile Facts: {facts_str}]")

        recent_entries = self.session_history[-(max_turns * 2):]
        if recent_entries:
            history_lines = [
                f"{'Boss' if item['role'] == 'user' else 'Veera'}: {item['content']}"
                for item in recent_entries
            ]
            sections.append("Recent dialogue context:\n" + "\n".join(history_lines))

        sections.append(f"Boss (current query): {current_query}")
        return "\n\n".join(sections)

    def get_chat_messages_for_llm(self, current_query: str, max_turns: int = 8) -> List[Dict[str, str]]:
        """Constructs an OpenAI-compatible message schema for external LLM backends."""
        messages: List[Dict[str, str]] = []
        if self.persistent_facts:
            facts_str = ", ".join(f"{k}: {v}" for k, v in self.persistent_facts.items())
            messages.append({
                "role": "system",
                "content": f"Verified profile facts regarding the user: {facts_str}",
            })

        recent_entries = self.session_history[-(max_turns * 2):]
        for entry in recent_entries:
            messages.append({"role": entry["role"], "content": entry["content"]})
        messages.append({"role": "user", "content": current_query})
        return messages
