"""
Live Services and Conversational Memory Command Router.

Routes weather, financial quotes, crypto rates, news, and persistent memory queries.
"""

from __future__ import annotations

import re

from veera.state.memory import get_memory
from veera.services.live_services import (
    get_live_weather, get_live_currency, get_crypto_price, get_top_news,
    CURRENCY_MAP,
)


def _handle_live_services(text: str) -> str | None:
    """Match live internet service intents: Weather, Currency, Crypto, News."""
    norm = text.lower().strip()

    # Weather
    m_weather = re.search(r"(?:weather|mausam|mosam|temperature|garmi|sardi)\s*(?:in|of|for|ka|ki|me|mein)?\s*(.+)?", norm)
    if m_weather or norm in ("weather", "mausam", "mausam batao", "mosam batao", "weather batao"):
        city = m_weather.group(1).strip() if (m_weather and m_weather.group(1)) else ""
        city = re.sub(r"\s*(?:ka|ki|hai|kya|batao|sunao|tell|me|please)$", "", city).strip()
        return get_live_weather(city)

    m_weather2 = re.search(r"^(.+?)\s+(?:ka|ki)?\s*(?:weather|mausam|mosam|temperature)$", norm)
    if m_weather2:
        return get_live_weather(m_weather2.group(1).strip())

    # Currency Exchange
    m_curr = re.search(r"(\d+\.?\d*)?\s*(?:the\s+)?(\w+)\s+(?:to|in|into|ka|ki|se)\s+(\w+)(?:\s+(?:rate|convert|exchange))?", norm)
    if m_curr:
        base_raw, target_raw = m_curr.group(2).lower(), m_curr.group(3).lower()
        if base_raw in CURRENCY_MAP or target_raw in CURRENCY_MAP:
            amount = float(m_curr.group(1)) if m_curr.group(1) else 1.0
            return get_live_currency(amount, base_raw, target_raw)

    m_simple_rate = re.search(r"^(?:the\s+)?(\w+)\s+(?:ka\s+)?(?:rate|price|value|ki\s+rate|ki\s+value|ki\s+price|ki\s+qeemat|qeemat|exchange\s+rate)(?:\s+batao)?$", norm)
    if m_simple_rate and m_simple_rate.group(1).lower() in CURRENCY_MAP:
        return get_live_currency(1.0, m_simple_rate.group(1).lower(), "PKR")

    # Cryptocurrency
    m_crypto = re.search(r"(?:crypto|cryptocurrency)?\s*(?:price|rate|value|qeemat|ka\s+rate|ki\s+price)?\s*(?:of|for|ka|ki)?\s*(bitcoin|btc|ethereum|eth|solana|sol|dogecoin|doge)", norm)
    if m_crypto:
        return get_crypto_price(m_crypto.group(1).lower().strip())

    m_crypto2 = re.search(r"^(bitcoin|btc|ethereum|eth|solana|sol|dogecoin|doge)\s+(?:ka\s+)?(?:price|rate|value|qeemat|ki\s+price|ki\s+rate|ki\s+value)(?:\s+batao)?$", norm)
    if m_crypto2:
        return get_crypto_price(m_crypto2.group(1).lower().strip())

    # Breaking News
    if re.search(r"\b(?:top news|latest news|breaking news|news sunao|news batao|khabar|khabrain|headlines|aaj ki news|aaj ki khabar|taza khabar|taza tareen)\b", norm) \
       or norm in ("news", "khabar", "khabrain", "headlines", "news batao"):
        m_count = re.search(r"(\d+)\s*(?:news|headlines|khabar)", norm)
        count = min(int(m_count.group(1)), 10) if m_count else 3
        return get_top_news(count)

    return None


def _handle_memory_command(text: str) -> str | None:
    """Match memory-related intents: remember facts, recall, repeat, forget, clear."""
    norm = text.lower().strip()
    memory = get_memory()

    m_remember = re.search(r"(?:remember|yaad\s*rakh(?:o|na)?|save|store|note\s*(?:down)?)\s+(?:that\s+)?(?:my\s+|mera\s+|meri\s+|mere\s+)(\w[\w\s]{0,20}?)\s+(?:is|hai|he|hain|=)\s+(.+)", norm)
    if not m_remember:
        m_remember = re.search(r"(?:mera\s+|meri\s+|mere\s+|my\s+)(\w[\w\s]{0,20}?)\s+(.+?)\s+(?:hai|he|is)\s*(?:yeh\s*)?(?:yaad\s*rakh(?:o|na)?)", norm)
    if m_remember:
        key, val = m_remember.group(1).strip(), m_remember.group(2).strip().rstrip(".")
        if key and val:
            return memory.save_fact(key, val)

    m_recall = re.search(r"(?:what\s+is\s+my|mera|meri|mere|my)\s+(\w[\w\s]{0,20}?)\s*(?:kya\s*hai|hai\s*kya|\?)?\.?\s*$", norm)
    if m_recall:
        fact = memory.recall_fact(m_recall.group(1).strip())
        if fact:
            return f"Boss, your {m_recall.group(1).strip()} is {fact}."

    if re.search(r"\b(?:repeat|dobara\s*bol|phir\s*se\s*bol|pichli\s*baat|last\s*answer|wahi\s*bol|repeat\s*karo)\b", norm) \
       or norm in ("repeat", "dobara bolo", "phir se bolo", "wahi bolo"):
        last = memory.get_last_response()
        return f"Sure Boss, I said: {last}" if last else "Boss, I haven't said anything yet in this session."

    if re.search(r"\b(?:what\s+do\s+you\s+remember|kya\s+yaad\s+hai|my\s+facts|saved\s+facts|list\s+facts|sab\s+yaad|memory\s+list)\b", norm):
        return memory.list_facts()

    m_forget = re.search(r"(?:forget|bhool\s*(?:jao|ja)|delete|remove|hata)\s+(?:my\s+|mera\s+|meri\s+|mere\s+)(\w[\w\s]{0,20})", norm)
    if m_forget:
        return memory.forget_fact(m_forget.group(1).strip())

    if re.search(r"\b(?:clear\s*(?:context|memory|conversation|history)|context\s*clear|memory\s*reset|reset\s*memory|sab\s*bhool\s*jao)\b", norm):
        memory.clear_session()
        return "Done Boss, I've cleared my conversation memory for this session."

    if re.search(r"\b(?:clear\s*all\s*facts|erase\s*(?:all\s*)?memory|delete\s*all\s*facts|sab\s*facts?\s*(?:delete|hata|mita))\b", norm):
        return memory.clear_all_facts()

    if re.search(r"\b(?:history\s*count|how\s*many\s*(?:messages|conversations)|kitni\s*(?:baat|conversation))\b", norm):
        return f"Boss, we've had {memory.get_history_count()} exchanges in this session so far."

    return None
