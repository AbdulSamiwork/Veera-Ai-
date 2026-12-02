"""
Autonomous Live Web Research, Information Retrieval, and Knowledge Synthesis Agent.
"""

from __future__ import annotations

import json
import logging
import os
import re
import urllib.request
from typing import Optional

from veera.agents.web_scraper import ddg_search as _ddg_search, fetch_page_text as _fetch_page_text
from veera.utils.paths import get_config_path

logger = logging.getLogger("veera.agents.research")


def _load_gemini_key() -> str:
    """Retrieves Google Gemini API key from environment variables or persistent storage."""
    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key
    config_path = get_config_path("config.json")
    try:
        with open(config_path, "r", encoding="utf-8") as file:
            config = json.load(file)
            return config.get("gemini_api_key", "").strip()
    except (OSError, json.JSONDecodeError):
        return ""


def _summarize_with_gemini(raw_text: str, user_query: str) -> Optional[str]:
    """Synthesizes raw scraped web corpus into a speech-ready natural language response."""
    api_key = _load_gemini_key()
    if not api_key or not raw_text.strip():
        return None

    prompt = (
        f"You are Veera, a voice assistant for Boss. The user asked: '{user_query}'. "
        f"Below is multi-source raw web text. Synthesize an accurate, concise answer in 2-3 sentences "
        f"suitable for text-to-speech. Do not use markdown syntax, asterisks, or bullet points. "
        f"Address the user as Boss.\n\nWeb Data:\n{raw_text[:4000]}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.3, "maxOutputTokens": 300},
    }
    models = ["gemini-2.0-flash", "gemini-1.5-flash"]

    try:
        import requests
        for model in models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            try:
                resp = requests.post(url, json=payload, timeout=10)
                if resp.status_code == 200:
                    text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                    cleaned = re.sub(r"[*_`#~\[\]\(\)]", "", text)
                    return re.sub(r"\s+", " ", cleaned).strip()
            except requests.RequestException:
                continue
    except ImportError:
        pass

    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        try:
            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(url, data=req_data, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=10) as response:
                parsed = json.loads(response.read().decode("utf-8"))
                text = parsed["candidates"][0]["content"]["parts"][0]["text"]
                cleaned = re.sub(r"[*_`#~\[\]\(\)]", "", text)
                return re.sub(r"\s+", " ", cleaned).strip()
        except Exception:
            continue
    return None


def deep_research(query: str) -> str:
    """Executes an end-to-end multi-source live web research and synthesis cycle."""
    search_results = _ddg_search(query, max_results=4)
    if not search_results:
        return f"Boss, I couldn't locate any current web data for '{query}'. Please rephrase the inquiry."

    corpus = ""
    for item in search_results:
        corpus += f"Source: {item['title']}\n{item['snippet']}\n\n"

    for item in search_results[:2]:
        link = item.get("url", "")
        if link.startswith("http"):
            page_text = _fetch_page_text(link, max_chars=1400)
            if page_text:
                corpus += f"Page Text ({item['title']}):\n{page_text}\n\n"

    synthesis = _summarize_with_gemini(corpus, query)
    if synthesis:
        return synthesis

    fallback = ". ".join(r["snippet"] for r in search_results[:3] if r.get("snippet"))
    if fallback:
        return f"Boss, here is what I located regarding '{query}': {fallback}"

    return f"Boss, records were retrieved but I was unable to synthesize a summary for '{query}'."


def get_live_score(query: str) -> str:
    """Retrieves real-time sports results, match fixtures, or live scorelines."""
    return deep_research(f"{query} live score today")


def get_stock_price(symbol: str) -> str:
    """Retrieves current equity valuation metrics and market trajectory."""
    return deep_research(f"{symbol} stock price today")


def research_topic(topic: str) -> str:
    """Executes an in-depth factual briefing on a designated topic."""
    return deep_research(f"{topic} latest verified information")


__all__ = [
    "deep_research",
    "get_live_score",
    "get_stock_price",
    "research_topic",
]
