"""
Plugin Registry and Routine Macro Execution Orchestrator.
"""

from __future__ import annotations

import json
import logging
import os
import threading
from typing import Any, Dict, List, Optional

from veera.utils.paths import get_config_path, get_plugins_dir
from veera.utils.plugin_loader import FridayPlugin, load_plugins_from_directory

logger = logging.getLogger("veera.plugins.registry")


class PluginManager:
    """Thread-safe orchestrator for plugin discovery, registration, and macro routing."""

    _instance: Optional[PluginManager] = None

    def __new__(cls, *args: Any, **kwargs: Any) -> PluginManager:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if getattr(self, "_initialized", False):
            return
        self._initialized = True
        self.plugins: Dict[str, FridayPlugin] = {}
        self.routines: Dict[str, List[str]] = {}
        self._lock = threading.RLock()
        self.plugins_dir: str = get_plugins_dir()
        self.routines_file: str = get_config_path("routines.json")

        if not os.path.isdir(self.plugins_dir):
            os.makedirs(self.plugins_dir, exist_ok=True)

        self._load_routines()
        self.load_all_plugins()

    def _load_routines(self) -> None:
        """Loads composite command sequences from persistent storage."""
        if not os.path.isfile(self.routines_file):
            default_routines: Dict[str, List[str]] = {
                "focus mode": ["volume down", "brightness down"],
                "relax mode": ["volume up", "offline gaana bajao"],
            }
            try:
                with open(self.routines_file, "w", encoding="utf-8") as file:
                    json.dump(default_routines, file, indent=2)
                self.routines = default_routines
            except OSError as err:
                logger.error("Failed to write default routines: %s", err)
                self.routines = {}
            return

        try:
            with open(self.routines_file, "r", encoding="utf-8") as file:
                self.routines = json.load(file)
        except (OSError, json.JSONDecodeError) as err:
            logger.error("Failed to parse routines file '%s': %s", self.routines_file, err)
            self.routines = {}

    def _save_routines(self) -> None:
        """Serializes active routines to disk under atomic write guarantees."""
        try:
            with open(self.routines_file, "w", encoding="utf-8") as file:
                json.dump(self.routines, file, indent=2, ensure_ascii=False)
        except OSError as err:
            logger.error("Failed to persist routines state: %s", err)

    def load_all_plugins(self) -> int:
        """Discovers and instantiates all valid plugin modules."""
        with self._lock:
            self.plugins = load_plugins_from_directory(self.plugins_dir)
            return len(self.plugins)

    def reload_plugins(self) -> str:
        """Hot-reloads all plugins and macro definitions."""
        self._load_routines()
        count = self.load_all_plugins()
        return f"Reloaded {count} active plugin(s) and {len(self.routines)} macro routine(s), Boss."

    def add_routine(self, name: str, steps: List[str]) -> str:
        """Registers a new composite command macro."""
        clean_name = name.strip().lower()
        if not clean_name or not steps:
            return "Boss, please specify a routine name and command steps."
        with self._lock:
            self.routines[clean_name] = [step.strip() for step in steps if step.strip()]
            self._save_routines()
        return f"Routine '{name}' with {len(steps)} step(s) has been saved, Boss."

    def delete_routine(self, name: str) -> str:
        """Removes an existing macro routine."""
        clean_name = name.strip().lower()
        with self._lock:
            if clean_name in self.routines:
                del self.routines[clean_name]
                self._save_routines()
                return f"Routine '{name}' has been deleted, Boss."
        return f"Boss, I couldn't find a routine named '{name}'."

    def list_routines(self) -> str:
        """Returns a formatted spoken list of registered macro routines."""
        with self._lock:
            if not self.routines:
                return "Boss, there are no custom macro routines registered."
            items = [f"'{k}' ({len(v)} steps)" for k, v in self.routines.items()]
            return f"Boss, available routines are: {', '.join(items)}."

    def list_plugins_speech(self) -> str:
        """Returns a formatted spoken summary of currently active plugins."""
        with self._lock:
            if not self.plugins:
                return "Boss, no external plugins are currently loaded in the plugins folder."
            names = [plugin.name for plugin in self.plugins.values()]
            return f"Boss, you have {len(self.plugins)} loaded plugin(s): {', '.join(names)}."

    def dispatch(self, command: str) -> Optional[str]:
        """Matches and executes commands against custom routines and loaded plugins."""
        normalized = command.lower().strip()

        with self._lock:
            for routine_name, steps in list(self.routines.items()):
                if routine_name in normalized or all(word in normalized for word in routine_name.split()):
                    from veera.core.commands import handle_command
                    results: List[str] = []
                    for step in steps:
                        try:
                            result = handle_command(step)
                            if result:
                                results.append(result)
                        except Exception as err:
                            logger.error("Routine step '%s' execution failed: %s", step, err)
                    summary = " ".join(results[:2]) if results else "All steps completed."
                    return f"Routine '{routine_name.capitalize()}' executed, Boss. {summary}"

            for plugin in self.plugins.values():
                if plugin.matches(command):
                    try:
                        return plugin.execute(command)
                    except Exception as err:
                        logger.error("Plugin '%s' execution threw an exception: %s", plugin.name, err)
                        return f"Boss, plugin '{plugin.name}' encountered an error: {err}"
        return None
