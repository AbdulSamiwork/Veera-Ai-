"""
Durable Knowledge Base and Persistent User Preference State.
"""

from __future__ import annotations

from datetime import datetime
import json
import logging
import os
from typing import Dict, Optional

logger = logging.getLogger("veera.memory.facts")


class FactsMemoryMixin:
    """Manages persistent key-value profile facts across sessions."""

    persistent_enabled: bool = True
    persistent_facts: Dict[str, str] = {}
    memory_file: str = ""

    def save_fact(self, key: str, value: str) -> str:
        """Persists a durable preference fact regarding the user."""
        if not self.persistent_enabled:
            return "Boss, persistent memory is disabled in configuration."

        try:
            from veera.services.security import get_security_manager
            if get_security_manager().is_incognito_active():
                return "Boss, incognito privacy mode is active. State is not committed to disk."
        except Exception:
            pass

        sanitized_key = key.strip().lower().replace(" ", "_")
        sanitized_val = value.strip()
        self.persistent_facts[sanitized_key] = sanitized_val
        self._write_persistent_facts()
        return f"Acknowledged Boss, I have recorded that your {sanitized_key.replace('_', ' ')} is {sanitized_val}."

    def recall_fact(self, key: str) -> Optional[str]:
        return self.persistent_facts.get(key.strip().lower().replace(" ", "_"))

    def forget_fact(self, key: str) -> str:
        sanitized_key = key.strip().lower().replace(" ", "_")
        if sanitized_key in self.persistent_facts:
            del self.persistent_facts[sanitized_key]
            self._write_persistent_facts()
            return f"Done Boss, I have purged your {sanitized_key.replace('_', ' ')} from memory."
        return f"Boss, no entry was found for '{sanitized_key.replace('_', ' ')}'."

    def list_facts(self) -> str:
        if not self.persistent_facts:
            return "Boss, no persistent profile attributes are currently on file."
        summaries = [f"your {k.replace('_', ' ')} is {v}" for k, v in self.persistent_facts.items()]
        return "Here is what I have retained, Boss: " + "; ".join(summaries) + "."

    def clear_all_facts(self) -> str:
        self.persistent_facts.clear()
        self._write_persistent_facts()
        return "Done Boss, all stored facts have been purged from disk."

    def _load_persistent_facts(self) -> None:
        if not self.persistent_enabled or not os.path.isfile(self.memory_file):
            return
        try:
            with open(self.memory_file, "r", encoding="utf-8") as file:
                payload = json.load(file)
                self.persistent_facts = payload.get("facts", {})
        except (OSError, json.JSONDecodeError) as err:
            logger.warning("Could not hydrate memory facts: %s", err)

    def _write_persistent_facts(self) -> None:
        try:
            payload = {
                "facts": self.persistent_facts,
                "last_updated": datetime.now().isoformat(),
            }
            with open(self.memory_file, "w", encoding="utf-8") as file:
                json.dump(payload, file, indent=2, ensure_ascii=False)
        except OSError as err:
            logger.error("Failed to commit persistent memory facts: %s", err)
