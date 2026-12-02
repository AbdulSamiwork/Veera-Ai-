"""
DuckDuckGo Web Scraping and DOM Content Extraction Helper.
"""

from __future__ import annotations

import html as html_lib
import json
import logging
import re
import urllib.parse
import urllib.request
from typing import Dict, List

logger = logging.getLogger("veera.agents.web_scraper")


def ddg_search(query: str, max_results: int = 5) -> List[Dict[str, str]]:
    """Performs zero-credential DuckDuckGo web search scraping."""
    results: List[Dict[str, str]] = []
    try:
        encoded = urllib.parse.quote_plus(query)
        url = f"https://html.duckduckgo.com/html/?q={encoded}"
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        )
        with urllib.request.urlopen(req, timeout=8) as response:
            html = response.read().decode("utf-8", errors="replace")
            titles = re.findall(r'class="result__a"[^>]*>([^<]+)</a>', html)
            snippets = re.findall(r'class="result__snippet"[^>]*>(.*?)</(?:a|td)', html, re.DOTALL)
            urls = re.findall(r'class="result__url"[^>]*href="([^"]*)"', html)

            for i in range(min(max_results, len(titles))):
                title = re.sub(r"<[^>]+>", "", titles[i]).strip()
                snippet = re.sub(r"<[^>]+>", "", snippets[i]).strip() if i < len(snippets) else ""
                link = urls[i] if i < len(urls) else ""
                results.append({"title": title, "snippet": snippet, "url": link})
    except Exception as err:
        logger.debug("DuckDuckGo HTML query failed: %s", err)

    if not results:
        try:
            encoded = urllib.parse.quote_plus(query)
            api_url = f"https://api.duckduckgo.com/?q={encoded}&format=json&no_redirect=1"
            req = urllib.request.Request(api_url, headers={"User-Agent": "VeeraAssistant/2.5"})
            with urllib.request.urlopen(req, timeout=6) as response:
                data = json.loads(response.read().decode("utf-8"))
                abstract = data.get("AbstractText", "")
                if abstract:
                    results.append({
                        "title": data.get("Heading", query),
                        "snippet": abstract,
                        "url": data.get("AbstractURL", ""),
                    })
        except Exception as err:
            logger.debug("DuckDuckGo instant answer query failed: %s", err)

    return results[:max_results]


def fetch_page_text(url: str, max_chars: int = 2000) -> str:
    """Extracts sanitized readable body text from target HTTP webpage."""
    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
        )
        with urllib.request.urlopen(req, timeout=8) as response:
            html = response.read().decode("utf-8", errors="replace")
            html = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL | re.IGNORECASE)
            html = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.DOTALL | re.IGNORECASE)
            html = re.sub(r"<[^>]+>", " ", html)
            text = re.sub(r"\s+", " ", html).strip()
            return html_lib.unescape(text)[:max_chars]
    except Exception:
        return ""
