"""
Cognitive Orchestrator and Query Router.

Coordinates memory injection, multi-tier provider cascades, and exchange recording.
"""

from __future__ import annotations

import os
from typing import Optional

from veera.core.brain_config import load_config
from veera.core.brain_providers import (
    query_gemini, query_groq, query_ollama, query_wikipedia,
)


def ask_brain(query: str) -> str:
    """Primary cognitive orchestrator for processing natural language inquiries."""
    from veera.state.memory import get_memory
    memory = get_memory()
    config = load_config()

    gemini_key = (os.getenv("GEMINI_API_KEY") or config.get("gemini_api_key", "")).strip()
    groq_key = (os.getenv("GROQ_API_KEY") or config.get("groq_api_key", "")).strip()
    ollama_url = config.get("ollama_url", "http://localhost:11434")
    ollama_model = config.get("ollama_model", "llama3")

    context_str = memory.get_context_for_llm(query)
    chat_messages = memory.get_chat_messages_for_llm(query)
    provider = config.get("llm_provider", "auto").lower()
    answer: Optional[str] = None

    if provider in ("groq", "llama") and groq_key:
        answer = query_groq(query, groq_key, history_messages=chat_messages)
    elif provider in ("gemini", "google") and gemini_key:
        answer = query_gemini(query, gemini_key, context=context_str)
    elif provider in ("ollama", "local"):
        answer = query_ollama(query, base_url=ollama_url, model=ollama_model, history_messages=chat_messages)
    else:
        # 'auto' mode: Ultra-fast cascade -> Groq LPU (<250ms) -> Gemini 2.0 Flash -> Ollama
        if groq_key:
            answer = query_groq(query, groq_key, history_messages=chat_messages)
        if not answer and gemini_key:
            answer = query_gemini(query, gemini_key, context=context_str)
        if not answer:
            answer = query_ollama(query, base_url=ollama_url, model=ollama_model, history_messages=chat_messages)

    if not answer and groq_key:
        answer = query_groq(query, groq_key, history_messages=chat_messages)
    if not answer and gemini_key:
        answer = query_gemini(query, gemini_key, context=context_str)
    if not answer:
        answer = query_ollama(query, base_url=ollama_url, model=ollama_model, history_messages=chat_messages)
    if not answer:
        wiki_ans = query_wikipedia(query)
        if wiki_ans:
            answer = f"According to Wikipedia, {wiki_ans}"

    if not answer:
        if groq_key or gemini_key:
            answer = (
                "Boss, I received your query, but both AI services returned an authentication or connection issue. "
                "Please verify your API key in config.json."
            )
        else:
            answer = (
                "Boss, I understood your question, but to answer complex queries, "
                "please add your free Gemini or Groq API key in config.json."
            )

    memory.add_exchange(query, answer)
    return answer
