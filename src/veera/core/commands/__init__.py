"""
Commands and Intent Routing Package.

Component-based architecture providing modular intent routers and central dispatch.
"""

from __future__ import annotations

from veera.core.commands.app_launcher import (
    APP_REGISTRY, FOLDER_REGISTRY, open_app, close_app, open_folder, web_search,
)
from veera.core.commands.parser import (
    extract_wake_word, is_exit_command, is_sleep_command,
    _normalise, _find_verb_and_target,
    OPEN_VERBS, CLOSE_VERBS, SEARCH_VERBS, APP_ALIASES, FOLDER_ALIASES,
)
from veera.core.commands.system_router import _handle_system_command, _handle_voice_command
from veera.core.commands.security_router import _handle_security_command
from veera.core.commands.media_router import _handle_media_and_smart_command, _handle_music_command
from veera.core.commands.live_router import _handle_live_services, _handle_memory_command
from veera.core.commands.comms_router import _handle_email_command, _handle_scheduler_command
from veera.core.commands.agent_router import (
    _handle_plugin_and_routine_command, _handle_brain_and_key_command,
    _handle_vision_command, _handle_pc_agent_command, _handle_web_research_command,
)
from veera.core.commands.dispatcher import handle_command

__all__ = [
    "handle_command",
    "extract_wake_word",
    "is_exit_command",
    "is_sleep_command",
    "open_app",
    "close_app",
    "open_folder",
    "web_search",
    "APP_REGISTRY",
    "FOLDER_REGISTRY",
    "_normalise",
    "_find_verb_and_target",
    "_handle_system_command",
    "_handle_voice_command",
    "_handle_security_command",
    "_handle_media_and_smart_command",
    "_handle_music_command",
    "_handle_live_services",
    "_handle_memory_command",
    "_handle_email_command",
    "_handle_scheduler_command",
    "_handle_plugin_and_routine_command",
    "_handle_brain_and_key_command",
    "_handle_vision_command",
    "_handle_pc_agent_command",
    "_handle_web_research_command",
]
