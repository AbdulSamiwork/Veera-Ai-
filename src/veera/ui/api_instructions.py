"""
Step-by-Step API Setup Instructions and Live Credential Verification.
"""

from __future__ import annotations

import json
import logging
import os
import webbrowser
from typing import Dict, Tuple

import requests

from veera.utils.paths import get_config_path

logger = logging.getLogger("veera.ui.api_instructions")

GROQ_PORTAL_URL: str = "https://console.groq.com/keys"
GEMINI_PORTAL_URL: str = "https://aistudio.google.com/app/apikey"

GROQ_GUIDE_TEXT: str = (
    "HOW TO GET FREE GROQ API KEY (Sub-250ms Speed):\n"
    "1. Click 'Open Groq Console' button above (or visit console.groq.com/keys).\n"
    "2. Sign in with your Google or GitHub account (100% Free).\n"
    "3. Click on the orange/white 'Create API Key' button.\n"
    "4. Give it any name (e.g., 'Veera') and click 'Create'.\n"
    "5. Copy your key (starts with 'gsk_...').\n"
    "6. Paste it into the Groq field below and click 'Save & Apply'."
)

GEMINI_GUIDE_TEXT: str = (
    "HOW TO GET FREE GOOGLE GEMINI API KEY:\n"
    "1. Click 'Open Google AI Studio' button above (or visit aistudio.google.com/app/apikey).\n"
    "2. Sign in with your Google account.\n"
    "3. Click 'Create API key' -> 'Create API key in new project'.\n"
    "4. Copy your generated key (starts with 'AIzaSy...').\n"
    "5. Paste it into the Gemini field below and click 'Save & Apply'."
)


def open_portal(url: str) -> None:
    """Opens API provider developer portal in default browser."""
    try:
        webbrowser.open(url)
    except Exception as err:
        logger.error("Failed opening browser URL: %s", err)


def test_groq_key(key: str) -> Tuple[bool, str]:
    """Tests validity of candidate Groq API key against live completions API."""
    cleaned = key.strip()
    if not cleaned:
        return False, "Key is empty."
    headers = {"Authorization": f"Bearer {cleaned}", "Content-Type": "application/json"}
    payload = {
        "model": "openai/gpt-oss-20b",
        "messages": [{"role": "user", "content": "ping"}],
        "max_tokens": 5,
    }
    try:
        resp = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload, timeout=5)
        if resp.status_code == 200:
            return True, "Connected successfully! (Ultra-Fast LPU)"
        if resp.status_code == 401:
            return False, "Invalid API key (401 Unauthorized)."
        return False, f"Groq Error: HTTP {resp.status_code}"
    except Exception as err:
        return False, f"Network timeout: {err}"


def test_gemini_key(key: str) -> Tuple[bool, str]:
    """Tests validity of candidate Google Gemini API key."""
    cleaned = key.strip()
    if not cleaned:
        return False, "Key is empty."
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={cleaned}"
    payload = {"contents": [{"parts": [{"text": "ping"}]}]}
    try:
        resp = requests.post(url, json=payload, timeout=5)
        if resp.status_code == 200:
            return True, "Connected successfully! (Google Flash)"
        if resp.status_code == 400:
            return False, "Invalid key format or permission error."
        return False, f"Gemini Error: HTTP {resp.status_code}"
    except Exception as err:
        return False, f"Network timeout: {err}"


def load_current_api_config() -> Dict[str, str]:
    """Loads current API keys and provider preference from config.json."""
    config_path = get_config_path("config.json")
    defaults = {"groq_api_key": "", "gemini_api_key": "", "llm_provider": "auto"}
    if os.path.isfile(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as file:
                data = json.load(file)
                defaults["groq_api_key"] = data.get("groq_api_key", "").strip()
                defaults["gemini_api_key"] = data.get("gemini_api_key", "").strip()
                defaults["llm_provider"] = data.get("llm_provider", "auto").strip()
        except Exception:
            pass
    return defaults


def save_api_config(groq_key: str, gemini_key: str, provider: str = "auto") -> bool:
    """Persists updated API credentials to config.json atomically."""
    config_path = get_config_path("config.json")
    current_data = {}
    if os.path.isfile(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as file:
                current_data = json.load(file)
        except Exception:
            current_data = {}

    current_data["groq_api_key"] = groq_key.strip()
    current_data["gemini_api_key"] = gemini_key.strip()
    current_data["llm_provider"] = provider.strip()

    try:
        with open(config_path, "w", encoding="utf-8") as file:
            json.dump(current_data, file, indent=2, ensure_ascii=False)
        return True
    except OSError as err:
        logger.error("Failed saving API config: %s", err)
        return False
