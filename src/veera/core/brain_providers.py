"""
Generative AI Providers and Inference Connectors.

Encapsulates Google Gemini Flash, Groq Cloud LPU, local Ollama, and Wikipedia extraction.
"""

from __future__ import annotations

import json
import logging
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

from veera.core.brain_config import SYSTEM_PROMPT, clean_text_for_speech

logger = logging.getLogger("veera.core.brain.providers")

_HTTP_SESSION: Optional[Any] = None
_ACTIVE_GEMINI_MODEL: Optional[str] = None
_ACTIVE_GROQ_MODEL: Optional[str] = None


def _get_http_session():
    global _HTTP_SESSION
    if _HTTP_SESSION is None:
        try:
            import requests
            _HTTP_SESSION = requests.Session()
            adapter = requests.adapters.HTTPAdapter(pool_connections=5, pool_maxsize=10, max_retries=1)
            _HTTP_SESSION.mount("https://", adapter)
            _HTTP_SESSION.mount("http://", adapter)
        except Exception:
            _HTTP_SESSION = None
    return _HTTP_SESSION


def query_gemini(prompt: str, api_key: str, context: str = "") -> Optional[str]:
    """Submits user prompt to Google Gemini Flash generative models with connection reuse."""
    global _ACTIVE_GEMINI_MODEL
    if not api_key:
        return None

    full_prompt = f"{SYSTEM_PROMPT}\n\n{context}" if context else f"{SYSTEM_PROMPT}\n\nUser Question: {prompt}"
    preferred_models = ["gemini-3.8-flash", "gemini-3.5-flash", "gemini-2.5-flash", "gemini-flash-latest", "gemini-1.5-flash"]
    if _ACTIVE_GEMINI_MODEL and _ACTIVE_GEMINI_MODEL in preferred_models:
        preferred_models.remove(_ACTIVE_GEMINI_MODEL)
        models_to_try = [_ACTIVE_GEMINI_MODEL] + preferred_models
    else:
        models_to_try = preferred_models

    payload = {
        "contents": [{"parts": [{"text": full_prompt}]}],
        "generationConfig": {"temperature": 0.7, "maxOutputTokens": 300},
    }

    session = _get_http_session()
    if session is not None:
        for model in models_to_try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            try:
                resp = session.post(url, json=payload, timeout=6)
                if resp.status_code == 200:
                    candidate = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                    _ACTIVE_GEMINI_MODEL = model
                    return clean_text_for_speech(candidate)
            except Exception:
                continue

    for model in models_to_try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        try:
            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(url, data=req_data, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=6) as response:
                result_json = json.loads(response.read().decode("utf-8"))
                candidate = result_json["candidates"][0]["content"]["parts"][0]["text"]
                _ACTIVE_GEMINI_MODEL = model
                return clean_text_for_speech(candidate)
        except Exception:
            continue

    return None


def query_groq(prompt: str, api_key: str, history_messages: Optional[List[Dict[str, str]]] = None) -> Optional[str]:
    """Submits query to Groq Cloud ultra-low latency LPU inference endpoints."""
    global _ACTIVE_GROQ_MODEL
    if not api_key:
        return None

    is_xai = api_key.startswith("xai-")
    url = "https://api.x.ai/v1/chat/completions" if is_xai else "https://api.groq.com/openai/v1/chat/completions"
    preferred_models = (
        ["grok-beta"] if is_xai else
        ["openai/gpt-oss-20b", "openai/gpt-oss-120b", "qwen/qwen3.8-27b", "allam-2-7b", "llama-3.1-8b-instant"]
    )
    if _ACTIVE_GROQ_MODEL and _ACTIVE_GROQ_MODEL in preferred_models:
        preferred_models.remove(_ACTIVE_GROQ_MODEL)
        models = [_ACTIVE_GROQ_MODEL] + preferred_models
    else:
        models = preferred_models

    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}", "User-Agent": "VeeraAssistant/2.5"}
    base_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history_messages:
        base_messages.extend(history_messages)
    else:
        base_messages.append({"role": "user", "content": prompt})

    session = _get_http_session()
    for model in models:
        payload = {"model": model, "messages": base_messages, "temperature": 0.6, "max_tokens": 150}
        try:
            resp = session.post(url, headers=headers, json=payload, timeout=4) if session else None
            if resp is None:
                import requests
                resp = requests.post(url, headers=headers, json=payload, timeout=4)
            if resp.status_code == 200:
                _ACTIVE_GROQ_MODEL = model
                return clean_text_for_speech(resp.json()["choices"][0]["message"]["content"])
        except Exception:
            continue
    return None


def query_ollama(
    prompt: str,
    base_url: str = "http://localhost:11434",
    model: str = "llama3",
    history_messages: Optional[List[Dict[str, str]]] = None,
) -> Optional[str]:
    """Submits query to locally hosted Ollama inference instance."""
    try:
        urllib.request.urlopen(base_url, timeout=1.0)
    except Exception:
        return None

    base_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history_messages:
        base_messages.extend(history_messages)
    else:
        base_messages.append({"role": "user", "content": prompt})

    url = f"{base_url.rstrip('/')}/api/chat"
    payload = {"model": model, "messages": base_messages, "stream": False}
    try:
        req_data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=req_data, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=15) as response:
            payload_resp = json.loads(response.read().decode("utf-8"))
            return clean_text_for_speech(payload_resp["message"]["content"])
    except Exception:
        return None


def query_wikipedia(topic: str) -> Optional[str]:
    """Retrieves concise factual summary from Wikipedia REST API as fallback."""
    import re
    cleaned = re.sub(r"^(who is|who was|what is|what are|tell me about|explain|kya hai|koun hai)\s+", "", topic.lower().strip())
    safe_title = urllib.parse.quote(cleaned.title().replace(" ", "_"))
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{safe_title}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "VeeraAssistant/2.5"})
        with urllib.request.urlopen(req, timeout=6) as response:
            extract = json.loads(response.read().decode("utf-8")).get("extract", "")
            if extract:
                return " ".join(re.split(r"(?<=[.!?])\s+", extract)[:2])
    except Exception:
        pass
    return None
