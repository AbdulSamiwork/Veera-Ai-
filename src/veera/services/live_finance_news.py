"""
Live Financial Metrics, Cryptocurrency Pricing, and RSS News Service.
"""

from __future__ import annotations

import html
import logging
import re
import xml.etree.ElementTree as ET
from typing import Dict

import requests

logger = logging.getLogger("veera.services.live.finance_news")

CURRENCY_MAP: Dict[str, str] = {
    "dollar": "USD", "usd": "USD", "$": "USD",
    "pkr": "PKR", "rupee": "PKR", "rupees": "PKR", "pakistani rupee": "PKR",
    "euro": "EUR", "eur": "EUR", "€": "EUR",
    "pound": "GBP", "gbp": "GBP", "£": "GBP",
    "dirham": "AED", "aed": "AED",
    "riyal": "SAR", "sar": "SAR",
    "cad": "CAD", "canadian dollar": "CAD",
    "aud": "AUD", "australian dollar": "AUD",
    "inr": "INR", "indian rupee": "INR",
}

CRYPTO_MAP: Dict[str, str] = {
    "bitcoin": "bitcoin", "btc": "bitcoin",
    "ethereum": "ethereum", "eth": "ethereum",
    "solana": "solana", "sol": "solana",
    "dogecoin": "dogecoin", "doge": "dogecoin",
}


def get_live_currency(amount: float = 1.0, base: str = "USD", target: str = "PKR") -> str:
    """Fetches real-time foreign currency exchange valuation between two fiat denominations."""
    base_code = CURRENCY_MAP.get(base.lower(), base.upper())
    target_code = CURRENCY_MAP.get(target.lower(), target.upper())
    url = f"https://open.er-api.com/v6/latest/{base_code}"
    try:
        response = requests.get(url, timeout=6)
        if response.status_code == 200:
            rates = response.json().get("rates", {})
            if target_code in rates:
                rate = rates[target_code]
                total = amount * rate
                if amount == 1.0:
                    return f"Boss, 1 {base_code} is currently trading at {rate:.2f} {target_code}."
                return f"Boss, {amount:g} {base_code} equals {total:,.2f} {target_code}."
            return f"Boss, I couldn't locate a conversion metric for {target_code}."
    except requests.RequestException as err:
        logger.error("Currency API request failed: %s", err)
        return f"Sorry Boss, currency exchange telemetry is unavailable: {err}"
    return "Sorry Boss, currency rate could not be retrieved."


def get_crypto_price(coin_name: str = "bitcoin") -> str:
    """Queries real-time spot pricing for digital assets via Binance with CoinGecko fallback."""
    coin_id = CRYPTO_MAP.get(coin_name.lower().strip(), coin_name.lower().strip())
    binance_symbols = {
        "bitcoin": "BTCUSDT",
        "ethereum": "ETHUSDT",
        "solana": "SOLUSDT",
        "dogecoin": "DOGEUSDT",
    }
    display = coin_name.strip().title()
    binance_symbol = binance_symbols.get(coin_id)
    if binance_symbol:
        try:
            resp = requests.get(
                f"https://api.binance.com/api/v3/ticker/price?symbol={binance_symbol}",
                timeout=5
            )
            if resp.status_code == 200:
                usd_price = float(resp.json().get("price", 0))
                if usd_price > 0:
                    pkr_price = usd_price * 278
                    try:
                        rate_resp = requests.get("https://open.er-api.com/v6/latest/USD", timeout=3)
                        if rate_resp.status_code == 200:
                            pkr_rate = rate_resp.json().get("rates", {}).get("PKR", 278)
                            pkr_price = usd_price * pkr_rate
                    except Exception:
                        pass
                    return (
                        f"Boss, {display} is trading at {usd_price:,.0f} US Dollars, "
                        f"which corresponds to approximately {pkr_price:,.0f} Pakistani Rupees."
                    )
        except requests.RequestException:
            pass

    try:
        cg_url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies=usd,pkr"
        cg_resp = requests.get(cg_url, timeout=6)
        if cg_resp.status_code == 200:
            payload = cg_resp.json()
            if coin_id in payload:
                usd_price = payload[coin_id].get("usd", 0)
                pkr_price = payload[coin_id].get("pkr", 0)
                return (
                    f"Boss, {display} is trading at {usd_price:,.0f} US Dollars, "
                    f"which corresponds to approximately {pkr_price:,.0f} Pakistani Rupees."
                )
    except requests.RequestException as err:
        logger.error("CoinGecko fallback failed: %s", err)
    return f"Sorry Boss, unable to acquire live market valuation for {coin_name}."


def get_top_news(count: int = 3) -> str:
    """Parses syndicated Google News RSS feeds to extract primary breaking headlines."""
    url = "https://news.google.com/rss?hl=en-PK&gl=PK&ceid=PK:en"
    headers = {"User-Agent": "VeeraAssistant/2.5"}
    try:
        response = requests.get(url, headers=headers, timeout=6)
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            headlines = []
            for item in root.findall(".//item")[:count]:
                raw_title = item.find("title").text if item.find("title") is not None else ""
                clean_title = html.unescape(raw_title)
                clean_title = re.split(r"\s+-\s+[^-]+$", clean_title)[0]
                if clean_title:
                    headlines.append(clean_title)
            if headlines:
                output = "Boss, here are today's top headlines: "
                for index, item_text in enumerate(headlines, 1):
                    output += f"Item {index}: {item_text}. "
                return output
    except Exception as err:
        logger.error("RSS news ingestion failed: %s", err)
        return f"Sorry Boss, news feed is temporarily unreachable: {err}"
    return "Sorry Boss, news items could not be retrieved at this time."
