"""
Plugin and Routine Macro Lifecycle Management Engine Facade.
"""

from __future__ import annotations

from typing import Optional

from veera.utils.plugin_loader import FridayPlugin
from veera.utils.plugin_registry import PluginManager

_global_plugin_manager: Optional[PluginManager] = None


def get_plugin_manager() -> PluginManager:
    """Provides thread-safe access to the singleton PluginManager instance."""
    global _global_plugin_manager
    if _global_plugin_manager is None:
        _global_plugin_manager = PluginManager()
    return _global_plugin_manager


__all__ = [
    "FridayPlugin",
    "PluginManager",
    "get_plugin_manager",
]
