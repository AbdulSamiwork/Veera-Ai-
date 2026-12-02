"""
Cognitive Reasoning and Brain Configuration Engine.
"""

from __future__ import annotations

import json
import logging
import os
import re
from typing import Any, Dict

from veera.utils.paths import get_config_path

logger = logging.getLogger("veera.core.brain.config")

SYSTEM_PROMPT = (
    "You are Veera, a loyal, intelligent, and polite AI voice assistant for your 'Boss'. "
    "Provide concise, conversational answers (1 to 2 sentences maximum) suitable for text-to-speech. "
    "Do not use markdown formatting, bullet symbols, asterisks, or code blocks. "
    "If the user asks in Roman Urdu, reply in natural, friendly Roman Urdu. "
    "If the user asks in English, reply in crisp English. Always address the user respectfully as Boss."
)


def load_config() -> Dict[str, Any]:
    """Retrieves cognitive engine configurations and API credentials from storage."""
    default_config: Dict[str, Any] = {
        "llm_provider": "auto",
        "gemini_api_key": "",
        "groq_api_key": "",
        "ollama_url": "http://localhost:11434",
        "ollama_model": "llama3",
        "max_response_sentences": 2,
    }
    config_file = get_config_path("config.json")
    if os.path.isfile(config_file):
        try:
            with open(config_file, "r", encoding="utf-8") as file:
                saved = json.load(file)
                default_config.update(saved)
        except (OSError, json.JSONDecodeError) as err:
            logger.warning("Failed parsing brain config: %s", err)
    return default_config


def save_config(updates: Dict[str, Any]) -> bool:
    """Commits modified cognitive settings to persistent storage."""
    config_file = get_config_path("config.json")
    try:
        current: Dict[str, Any] = {}
        if os.path.isfile(config_file):
            with open(config_file, "r", encoding="utf-8") as file:
                current = json.load(file)
        current.update(updates)
        with open(config_file, "w", encoding="utf-8") as file:
            json.dump(current, file, indent=2, ensure_ascii=False)
        return True
    except OSError as err:
        logger.error("Failed saving brain config: %s", err)
        return False


def set_gemini_key(key: str) -> str:
    """Configures Google Gemini API credential."""
    cleaned = key.strip()
    if not cleaned:
        return "Boss, please provide a valid Gemini API key."
    if save_config({"gemini_api_key": cleaned}):
        return "Google Gemini API key committed to configuration, Boss."
    return "Failed to commit Gemini key to configuration, Boss."


def set_groq_key(key: str) -> str:
    """Configures Groq Cloud API credential."""
    cleaned = key.strip()
    if not cleaned:
        return "Boss, please provide a valid Groq API key."
    if save_config({"groq_api_key": cleaned}):
        return "Groq Cloud API key committed to configuration, Boss."
    return "Failed to commit Groq key to configuration, Boss."


def set_llm_provider(provider: str) -> str:
    """Sets active inference provider strategy ('auto', 'gemini', 'groq', 'ollama')."""
    target = provider.lower().strip()
    if target in ("gemini", "google"):
        save_config({"llm_provider": "gemini"})
        return "Primary reasoning engine assigned to Google Gemini, Boss."
    if target in ("groq", "llama", "xai"):
        save_config({"llm_provider": "groq"})
        return "Primary reasoning engine assigned to Groq Llama 3 Cloud, Boss."
    if target in ("ollama", "local", "offline"):
        save_config({"llm_provider": "ollama"})
        return "Primary reasoning engine assigned to Local Offline Ollama, Boss."
    if target in ("auto", "default", "smart"):
        save_config({"llm_provider": "auto"})
        return "Primary reasoning engine assigned to Auto Intelligent Cascade, Boss."
    return "Boss, supported AI providers are 'auto', 'gemini', 'groq', and 'ollama'."


def get_brain_status() -> str:
    """Returns telemetry regarding cognitive models and active provider credentials."""
    cfg = load_config()
    gem_key = (os.getenv("GEMINI_API_KEY") or cfg.get("gemini_api_key", "")).strip()
    grq_key = (os.getenv("GROQ_API_KEY") or cfg.get("groq_api_key", "")).strip()
    provider = cfg.get("llm_provider", "auto")
    gem_status = f"Online (ends with ...{gem_key[-4:]})" if len(gem_key) >= 6 else ("Configured" if gem_key else "Not set")
    grq_status = f"Online (ends with ...{grq_key[-4:]})" if len(grq_key) >= 6 else ("Configured" if grq_key else "Not set")
    return f"Boss, active cognitive strategy is '{provider}'. Google Gemini is {gem_status}, and Groq Cloud is {grq_status}."


def clean_text_for_speech(text: str) -> str:
    """Strips markdown formatting artifacts, code blocks, and emojis for TTS clarity."""
    cleaned = re.sub(r"[*_`#~\[\]\(\)]", "", text)
    return re.sub(r"\s+", " ", cleaned).strip()
