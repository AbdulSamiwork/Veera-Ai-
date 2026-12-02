"""
Plugin Interface and Dynamic Module Discovery Loader.
"""

from __future__ import annotations

import importlib.util
import inspect
import logging
import os
import re
import sys
from typing import Dict, List

from veera.utils.paths import PROJECT_ROOT

logger = logging.getLogger("veera.plugins.loader")


class FridayPlugin:
    """Abstract Base Class defining the contract for dynamically loaded plugins."""

    name: str = "Base Plugin"
    description: str = "Base plugin description"
    triggers: List[str] = []
    enabled: bool = True

    def matches(self, command: str) -> bool:
        """Evaluates whether an incoming command activates this plugin."""
        if not self.enabled:
            return False
        normalized = command.lower().strip()
        for trigger in self.triggers:
            trigger_lower = trigger.lower().strip()
            if re.search(rf"\b{re.escape(trigger_lower)}\b", normalized) or trigger_lower in normalized:
                return True
        return False

    def execute(self, command: str) -> str:
        """Executes the business logic of the plugin."""
        raise NotImplementedError("Concrete plugins must implement execute().")


def setup_legacy_compat_bridge() -> None:
    """Installs backward-compatibility module bridges into sys.modules."""
    try:
        import veera.services.live_services as _ls
        import veera.services.media_controls as _mc
        import veera.services.music_player as _mp
        import veera.services.scheduler as _sched
        import veera.services.system_controls as _sc
        import veera.state.memory as _mem
        import veera.utils.plugin_manager as _pm

        compat_map = {
            "plugin_manager": _pm,
            "live_services": _ls,
            "memory": _mem,
            "scheduler": _sched,
            "system_controls": _sc,
            "media_controls": _mc,
            "music_player": _mp,
        }
        for mod_name, mod_ref in compat_map.items():
            if mod_name not in sys.modules:
                sys.modules[mod_name] = mod_ref
    except Exception as compat_err:
        logger.debug("Plugin legacy compatibility bridge notice: %s", compat_err)


def load_plugins_from_directory(plugins_dir: str) -> Dict[str, FridayPlugin]:
    """Scans and loads all valid FridayPlugin subclasses from a directory."""
    plugins: Dict[str, FridayPlugin] = {}
    if not os.path.isdir(plugins_dir):
        return plugins

    for path_entry in (str(PROJECT_ROOT), plugins_dir):
        if path_entry not in sys.path:
            sys.path.insert(0, path_entry)

    setup_legacy_compat_bridge()

    for filename in os.listdir(plugins_dir):
        if not filename.endswith(".py") or filename.startswith("__"):
            continue

        module_name = f"plugin_{os.path.splitext(filename)[0]}"
        filepath = os.path.join(plugins_dir, filename)
        try:
            spec = importlib.util.spec_from_file_location(module_name, filepath)
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                sys.modules[module_name] = module
                spec.loader.exec_module(module)

                for _, candidate in inspect.getmembers(module, inspect.isclass):
                    if issubclass(candidate, FridayPlugin) and candidate is not FridayPlugin:
                        instance = candidate()
                        plugins[instance.name.lower()] = instance
        except Exception as err:
            logger.warning("Failed to initialize plugin module '%s': %s", filename, err)

    return plugins
