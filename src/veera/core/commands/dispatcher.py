"""
Central Command Dispatcher.

Orchestrates priority cascades across security, hardware, media, communications, agents, and LLM reasoning.
"""

from __future__ import annotations

import logging

from veera.state.memory import get_memory
from veera.core.brain import ask_brain
from veera.core.fast_router import try_fast_route
from veera.core.commands.parser import _find_verb_and_target
from veera.core.commands.app_launcher import (
    APP_REGISTRY, FOLDER_REGISTRY, open_app, close_app, open_folder, web_search,
)
from veera.core.commands.security_router import _handle_security_command
from veera.core.commands.system_router import _handle_system_command, _handle_voice_command
from veera.core.commands.media_router import _handle_media_and_smart_command, _handle_music_command
from veera.core.commands.live_router import _handle_live_services, _handle_memory_command
from veera.core.commands.comms_router import _handle_email_command, _handle_scheduler_command
from veera.core.commands.agent_router import (
    _handle_plugin_and_routine_command, _handle_brain_and_key_command,
    _handle_vision_command, _handle_pc_agent_command, _handle_web_research_command,
)

logger = logging.getLogger("veera.core.commands.dispatcher")


def handle_command(text: str) -> str:
    """
    Parse text for intent and execute the matching task.
    Returns a human-readable status / response message for Friday to speak.
    """
    memory = get_memory()

    # 0. Sub-millisecond deterministic fast router
    fast_matched, fast_resp = try_fast_route(text)
    if fast_matched and fast_resp:
        memory.add_exchange(text, fast_resp)
        return fast_resp

    # 1. Security protocols & sensitive command guard
    sec_response, text = _handle_security_command(text)
    if sec_response:
        memory.add_exchange(text, sec_response)
        return sec_response

    # 2. AI Brain configuration & key commands
    brain_resp = _handle_brain_and_key_command(text)
    if brain_resp:
        memory.add_exchange(text, brain_resp)
        return brain_resp

    # 3. Vision & screen intelligence
    vision_resp = _handle_vision_command(text)
    if vision_resp:
        memory.add_exchange(text, vision_resp)
        return vision_resp

    # 4. PC automation agent
    pc_resp = _handle_pc_agent_command(text)
    if pc_resp:
        memory.add_exchange(text, pc_resp)
        return pc_resp

    # 5. Web deep research
    research_resp = _handle_web_research_command(text)
    if research_resp:
        memory.add_exchange(text, research_resp)
        return research_resp

    # 6. Voice personality & speech engine
    voice_resp = _handle_voice_command(text)
    if voice_resp:
        memory.add_exchange(text, voice_resp)
        return voice_resp

    # 7. Built-in music player & Spotify
    music_resp = _handle_music_command(text)
    if music_resp:
        memory.add_exchange(text, music_resp)
        return music_resp

    # 8. Dynamic plugins & macro routines
    plugin_resp = _handle_plugin_and_routine_command(text)
    if plugin_resp:
        memory.add_exchange(text, plugin_resp)
        return plugin_resp

    # 9. Conversation memory commands
    mem_resp = _handle_memory_command(text)
    if mem_resp:
        memory.add_exchange(text, mem_resp)
        return mem_resp

    # 10. System & hardware control
    sys_resp = _handle_system_command(text)
    if sys_resp:
        memory.add_exchange(text, sys_resp)
        return sys_resp

    # 11. Media & smart automation
    media_resp = _handle_media_and_smart_command(text)
    if media_resp:
        memory.add_exchange(text, media_resp)
        return media_resp

    # 12. Live internet services (Weather, Currency, News)
    live_resp = _handle_live_services(text)
    if live_resp:
        memory.add_exchange(text, live_resp)
        return live_resp

    # 13. Email & communications hub
    email_resp = _handle_email_command(text)
    if email_resp:
        memory.add_exchange(text, email_resp)
        return email_resp

    # 14. Task scheduler, reminders, alarms & todos
    sched_resp = _handle_scheduler_command(text)
    if sched_resp:
        memory.add_exchange(text, sched_resp)
        return sched_resp

    # 15. Check app/folder/search intent
    result = _find_verb_and_target(text)
    if result is None:
        return ask_brain(text)

    action, _alias, canonical = result

    if action == "search":
        resp = web_search(canonical)
        memory.add_exchange(text, resp)
        return resp

    if action == "open":
        if canonical in FOLDER_REGISTRY:
            resp = open_folder(canonical)
        elif canonical in APP_REGISTRY:
            resp = open_app(canonical)
        else:
            resp = f"I don't know how to open '{canonical}'."
        memory.add_exchange(text, resp)
        return resp

    if action == "close":
        if canonical in APP_REGISTRY:
            resp = close_app(canonical)
        else:
            resp = "I can only close applications, not folders."
        memory.add_exchange(text, resp)
        return resp

    return "Something went wrong while processing the command."
