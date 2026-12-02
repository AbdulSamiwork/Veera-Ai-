"""
Autonomous Agents and Cognitive Extensions Command Router.

Routes Vision Agent, PC Automation Agent, Web Researcher, AI Key config, and Dynamic Plugins.
"""

from __future__ import annotations

import re

from veera.core.commands.parser import _normalise
from veera.core.brain import (
    set_gemini_key, set_groq_key, set_llm_provider, get_brain_status,
)
from veera.utils.plugin_manager import get_plugin_manager
from veera.agents.vision_agent import (
    analyze_screen, analyze_active_window, debug_screen_error,
    read_screen_document, analyze_image_file,
)
from veera.agents.pc_agent import (
    optimize_pc, create_project, organize_downloads,
    run_deep_diagnostics, check_network_speed, kill_heavy_processes,
    execute_workflow,
)
from veera.agents.web_researcher import (
    deep_research, get_live_score, get_stock_price, research_topic,
)


def _handle_plugin_and_routine_command(text: str) -> str | None:
    """Match plugin management, macro routine triggers, and dynamically loaded plugins."""
    norm = text.lower().strip()
    pm = get_plugin_manager()

    if re.search(r"\b(?:list\s*plugins?|available\s*plugins?|plugins?\s*list|show\s*plugins?)\b", norm):
        return pm.list_plugins_speech()

    if re.search(r"\b(?:reload\s*plugins?|refresh\s*plugins?|plugins?\s*reload)\b", norm):
        return pm.reload_plugins()

    if re.search(r"\b(?:list\s*routines?|available\s*routines?|routines?\s*list|show\s*routines?)\b", norm):
        return pm.list_routines()

    return pm.dispatch(text)


def _handle_brain_and_key_command(text: str) -> str | None:
    """Handle runtime AI configuration and API key setting."""
    norm = _normalise(text)

    if re.search(r"\b(?:ai status|brain status|api key status|api keys status|api status|check api|ai telemetry)\b", norm):
        return get_brain_status()

    m_switch = re.search(r"\b(?:switch ai to|ai model badlo|change ai to|switch provider to)\s+(gemini|groq|llama|ollama|auto)\b", norm)
    if m_switch:
        return set_llm_provider(m_switch.group(1))

    m_gem = re.search(r"\b(?:set gemini (?:api )?key|gemini key set karo|gemini api key)\s+([A-Za-z0-9_\-\.]+)", text, re.IGNORECASE)
    if m_gem:
        return set_gemini_key(m_gem.group(1).strip())

    m_groq = re.search(r"\b(?:set groq (?:api )?key|groq key set karo|groq api key)\s+([A-Za-z0-9_\-\.]+)", text, re.IGNORECASE)
    if m_groq:
        return set_groq_key(m_groq.group(1).strip())

    return None


def _handle_vision_command(text: str) -> str | None:
    """Match vision and screen analysis intents."""
    norm = text.lower().strip()

    if re.search(r"\b(?:debug\s*(?:my\s*)?screen|screen\s*(?:error|bug)\s*(?:debug|solve|fix|dekho)|error\s*(?:debug|solve|fix)\s*karo|screen\s*par\s*(?:jo\s*)?error)\b", norm):
        return debug_screen_error()

    if re.search(r"\b(?:read\s*(?:screen\s*)?document|screen\s*document\s*parho|chart\s*explain|graph\s*explain|diagram\s*(?:analyze|explain|dekho)|receipt\s*(?:read|parho))\b", norm):
        return read_screen_document()

    if re.search(r"\b(?:active\s*window\s*(?:dekho|analyze|check)|ye\s*window\s*(?:analyze|dekho)|analyze\s*this\s*window|current\s*window\s*(?:dekho|analyze))\b", norm):
        return analyze_active_window()

    if re.search(r"\b(?:screen\s*(?:dekho|analyze|check|dekhao)|look\s*(?:at\s*)?(?:my\s*)?screen|what\s*is\s*on\s*(?:my\s*)?screen|meri\s*screen\s*dekho|screen\s*kya\s*hai|screen\s*par\s*kya\s*hai)\b", norm):
        custom = re.sub(r"\b(?:screen\s*(?:dekho|analyze|check|dekhao)|look\s*(?:at\s*)?(?:my\s*)?screen|what\s*is\s*on\s*(?:my\s*)?screen|meri\s*screen\s*dekho|and|aur)\b", "", norm).strip()
        return analyze_screen(custom)

    m_img = re.search(r"(?:analyze|dekho|check)\s+(?:image|photo|picture|tasveer)\s+(.+)", norm)
    if m_img:
        return analyze_image_file(m_img.group(1).strip())

    return None


def _handle_pc_agent_command(text: str) -> str | None:
    """Match PC automation, optimization, and workflow intents."""
    norm = text.lower().strip()

    if re.search(r"\b(?:pc\s*optimize|system\s*clean|pc\s*clean|cleanup\s*karo|speed\s*up\s*(?:pc|system)|temp\s*files?\s*(?:delete|clean|clear)|junk\s*(?:clean|delete|clear)|optimize\s*(?:my\s*)?(?:pc|system|computer))\b", norm):
        return optimize_pc()

    if re.search(r"\b(?:deep\s*diagnostics|full\s*(?:system\s*)?(?:check|diagnostic|scan)|system\s*diagnostics|hardware\s*report|pc\s*report)\b", norm):
        return run_deep_diagnostics()

    if re.search(r"\b(?:organize\s*(?:my\s*)?downloads|downloads\s*(?:organize|sort|arrange)\s*karo|sort\s*(?:my\s*)?downloads|downloads\s*saaf\s*karo)\b", norm):
        return organize_downloads()

    if re.search(r"\b(?:internet\s*(?:speed|check)|network\s*(?:speed|check|test)|ping\s*test|net\s*speed|speed\s*test|connectivity\s*check)\b", norm):
        return check_network_speed()

    if re.search(r"\b(?:kill\s*heavy\s*(?:process|app)|heavy\s*process\s*(?:kill|band)|ram\s*free\s*karo|free\s*(?:up\s*)?ram|memory\s*free\s*karo|stuck\s*apps?\s*(?:kill|close|band))\b", norm):
        return kill_heavy_processes()

    m_proj = re.search(r"(?:create|banao|new|naya)\s+(?:(python|py|web|html)\s+)?project\s+(.+)", norm)
    if not m_proj:
        m_proj = re.search(r"(?:naya|new)\s+(?:(python|py|web|html)\s+)?project\s+(?:banao\s+)?(.+)", norm)
    if m_proj:
        proj_type = m_proj.group(1) or "python"
        proj_name = re.sub(r"\s*(banao|create|karo)$", "", m_proj.group(2).strip()).strip()
        if proj_name:
            return create_project(proj_name, proj_type)

    m_wf = re.search(r"(office|study|gaming|work|dev)\s*mode\s*(?:activate|chalu|on|start|laga)", norm)
    if m_wf:
        wf_name = m_wf.group(1).strip()
        return execute_workflow("office" if wf_name in ("work", "dev") else wf_name)

    return None


def _handle_web_research_command(text: str) -> str | None:
    """Match deep web research, live scores, and stock price intents."""
    norm = text.lower().strip()

    m_score = re.search(r"(?:live\s*score|match\s*(?:ka\s*)?score|score\s*(?:batao|kya\s*hai)|cricket\s*score|football\s*score|ipl\s*score)(?:\s*(?:of|for|ka)?\s*(.+))?", norm)
    if m_score:
        return get_live_score(m_score.group(1).strip() if m_score.group(1) else "Pakistan cricket")

    m_stock = re.search(r"(\w+)\s+(?:stock|share|shares)\s*(?:price|rate|value|ki\s*price|ka\s*rate)?", norm)
    if m_stock and re.search(r"\b(?:stock|share|shares)\b", norm):
        return get_stock_price(m_stock.group(1).upper().strip())

    m_research = re.search(r"(?:research\s*karo|deep\s*(?:search|research)|web\s*(?:search|research)\s*karo|internet\s*se\s*(?:search|dhundo)|investigate)\s+(.+)", norm)
    if m_research:
        return deep_research(m_research.group(1).strip())

    m_latest = re.search(r"(?:latest|taza|current|real\s*time|abhi)\s+(?:(?:news|information|info|update)\s+(?:about|on|of|ke\s*baare)?\s*)?(.+)", norm)
    if m_latest and re.search(r"\b(?:latest|taza|real\s*time)\b", norm):
        query = m_latest.group(1).strip()
        if query and len(query) > 3:
            return research_topic(query)

    return None
