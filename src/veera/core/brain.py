"""
Cognitive Reasoning and Brain Facade.

Provides backward-compatible re-exports for LLM configurations, inference providers, and brain router.
"""

from __future__ import annotations

from veera.core.brain_config import (
    SYSTEM_PROMPT,
    load_config,
    save_config,
    set_gemini_key,
    set_groq_key,
    set_llm_provider,
    get_brain_status,
    clean_text_for_speech,
)
from veera.core.brain_providers import (
    query_gemini,
    query_groq,
    query_ollama,
    query_wikipedia,
)
from veera.core.brain_router import ask_brain

__all__ = [
    "SYSTEM_PROMPT",
    "load_config",
    "save_config",
    "set_gemini_key",
    "set_groq_key",
    "set_llm_provider",
    "get_brain_status",
    "clean_text_for_speech",
    "query_gemini",
    "query_groq",
    "query_ollama",
    "query_wikipedia",
    "ask_brain",
]
