"""
Audio Engine Configuration and Voice Model Registry.
"""

from __future__ import annotations

import json
import logging
import os
import re
from typing import Any, Dict, Optional

from veera.utils.paths import get_config_path

logger = logging.getLogger("veera.core.audio.config")

VOICE_ROSTER: Dict[str, Dict[str, str]] = {
    "aria": {"id": "en-US-AriaNeural", "name": "Aria", "desc": "US Female Neural (Default)", "lang": "en"},
    "jenny": {"id": "en-US-JennyNeural", "name": "Jenny", "desc": "US Female Neural (Friendly)", "lang": "en"},
    "sonia": {"id": "en-GB-SoniaNeural", "name": "Sonia", "desc": "British Female Neural", "lang": "en"},
    "guy": {"id": "en-US-GuyNeural", "name": "Guy", "desc": "US Male Neural", "lang": "en"},
    "christopher": {"id": "en-US-ChristopherNeural", "name": "Christopher", "desc": "US Male Neural (Deep)", "lang": "en"},
    "uzma": {"id": "ur-PK-UzmaNeural", "name": "Uzma", "desc": "Pakistani Urdu Female Neural", "lang": "ur"},
    "asad": {"id": "ur-PK-AsadNeural", "name": "Asad", "desc": "Pakistani Urdu Male Neural", "lang": "ur"},
}


def load_audio_config() -> Dict[str, Any]:
    """Retrieves TTS synthesis parameters and active voice configurations."""
    defaults: Dict[str, Any] = {
        "tts_engine": "edge-tts",
        "voice": "en-US-AriaNeural",
        "speech_rate": "+15%",
    }
    config_file = get_config_path("config.json")
    if os.path.isfile(config_file):
        try:
            with open(config_file, "r", encoding="utf-8") as file:
                saved = json.load(file)
                defaults.update({k: saved[k] for k in defaults if k in saved})
        except (OSError, json.JSONDecodeError) as err:
            logger.warning("Could not read audio config: %s", err)
    return defaults


def save_audio_config(updates: Dict[str, Any]) -> bool:
    """Serializes updated speech synthesis settings to configuration storage."""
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
        logger.error("Failed persisting audio configuration: %s", err)
        return False


def set_voice(voice_query: str) -> str:
    """Configures the active neural TTS voice model by alias or identifier."""
    target = voice_query.lower().strip()
    for alias, meta in VOICE_ROSTER.items():
        if alias in target or meta["name"].lower() in target:
            save_audio_config({"voice": meta["id"], "tts_engine": "edge-tts"})
            return f"Voice switched to {meta['name']} ({meta['id']}), Boss."
    for meta in VOICE_ROSTER.values():
        if meta["id"].lower() == target:
            save_audio_config({"voice": meta["id"], "tts_engine": "edge-tts"})
            return f"Voice switched to {meta['name']} ({meta['id']}), Boss."
    return f"Boss, no voice matched '{voice_query}'. Options: Aria, Jenny, Sonia, Guy, Christopher, Uzma, Asad."


def set_speech_rate(rate_text: str) -> str:
    """Adjusts speech tempo based on percentage or natural speed qualifiers."""
    query = rate_text.lower().strip()
    rate_val = "+15%"
    if any(w in query for w in ["tez", "fast", "faster", "zyada", "quick", "speed up"]):
        rate_val = "+30%"
    elif any(w in query for w in ["dhire", "aahista", "slow", "slower", "kam", "slow down"]):
        rate_val = "-20%"
    elif any(w in query for w in ["normal", "default", "standard", "reset"]):
        rate_val = "+0%"
    else:
        m = re.search(r"([+-]?\d+)\s*%", query)
        if m:
            rate_val = f"{int(m.group(1)):+d}%"
    save_audio_config({"speech_rate": rate_val})
    return f"Speaking tempo calibrated to {rate_val}, Boss."


def set_tts_engine(engine_name: str) -> str:
    """Toggles primary speech output between cloud Edge-TTS and offline SAPI5."""
    query = engine_name.lower().strip()
    if any(w in query for w in ["neural", "edge", "online", "cloud", "ai", "natural"]):
        save_audio_config({"tts_engine": "edge-tts"})
        return "TTS engine switched to High-Fidelity Edge Neural Voice, Boss."
    if any(w in query for w in ["local", "offline", "sapi", "windows"]):
        save_audio_config({"tts_engine": "local"})
        return "TTS engine switched to Instant Local Offline Voice, Boss."
    return "Boss, please select either 'neural' or 'local' TTS engine."


def list_available_voices() -> str:
    """Returns spoken listing of configured neural voice profiles."""
    items = [f"{v['name']} ({v['desc']})" for v in VOICE_ROSTER.values()]
    return f"Boss, available neural voices are: {', '.join(items)}."


def get_voice_status() -> str:
    """Returns current active TTS configuration telemetry."""
    cfg = load_audio_config()
    eng = cfg.get("tts_engine", "edge-tts")
    voice_id = cfg.get("voice", "en-US-AriaNeural")
    rate = cfg.get("speech_rate", "+15%")
    voice_name = next((v["name"] for v in VOICE_ROSTER.values() if v["id"] == voice_id), voice_id)
    return f"Boss, active TTS engine is {eng}, voice profile is {voice_name}, rate is {rate}."
