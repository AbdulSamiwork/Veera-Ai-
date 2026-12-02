"""
Conversation Memory and Persistent Fact Engine.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict, Optional

from veera.state.memory_facts import FactsMemoryMixin
from veera.state.memory_session import SessionMemoryMixin
from veera.utils.paths import get_config_path

logger = logging.getLogger("veera.memory")


def _load_config_memory_settings() -> Dict[str, Any]:
    defaults: Dict[str, Any] = {
        "memory_enabled": True,
        "max_history": 20,
        "persistent_memory": True,
    }
    config_path = get_config_path("config.json")
    try:
        with open(config_path, "r", encoding="utf-8") as file:
            saved = json.load(file)
            defaults.update({k: saved[k] for k in defaults if k in saved})
    except (OSError, json.JSONDecodeError):
        pass
    return defaults


class ConversationMemory(SessionMemoryMixin, FactsMemoryMixin):
    """Coordinates active dialogue turns and on-disk semantic user preferences."""

    def __init__(self) -> None:
        settings = _load_config_memory_settings()
        self.enabled: bool = settings["memory_enabled"]
        self.max_history: int = settings["max_history"]
        self.persistent_enabled: bool = settings["persistent_memory"]

        self.session_history = []
        self.persistent_facts = {}
        self.memory_file: str = get_config_path("memory.json")
        self._load_persistent_facts()


_memory_instance: Optional[ConversationMemory] = None


def get_memory() -> ConversationMemory:
    """Provides thread-safe access to the singleton ConversationMemory instance."""
    global _memory_instance
    if _memory_instance is None:
        _memory_instance = ConversationMemory()
    return _memory_instance


__all__ = [
    "ConversationMemory",
    "get_memory",
    "_load_config_memory_settings",
]
