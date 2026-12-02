"""
Text-to-Speech (TTS) Synthesis Engine.

Orchestrates neural Edge-TTS synthesis, audio disk caching,
native Windows MCI MP3 streaming, and local SAPI5 fallbacks.
"""

from __future__ import annotations

import asyncio
import ctypes
import hashlib
import logging
import os
import re
import threading
import time
from typing import Optional

import pyttsx3

from veera.core.audio_config import load_audio_config
from veera.utils.paths import get_config_path

logger = logging.getLogger("veera.core.tts")

_TTS_CACHE_DIR = os.path.join(os.path.dirname(get_config_path("config.json")), "cache", "tts")
os.makedirs(_TTS_CACHE_DIR, exist_ok=True)


def _prewarm_tts_cache() -> None:
    """Pre-synthesizes frequent phrases in background for instant speech output."""
    def _worker() -> None:
        common = [
            "Yes Boss?",
            "Boss. What can I do for you?",
            "Going to sleep, Boss. Call me anytime.",
            "Going back to sleep, Boss.",
            "Allah Hafiz! Have a great day. Take care!",
        ]
        cfg = load_audio_config()
        voice = cfg.get("voice", "en-US-AriaNeural")
        rate = cfg.get("speech_rate", "+15%")
        for phrase in common:
            cache_key = hashlib.md5(f"{phrase}_{voice}_{rate}".encode("utf-8")).hexdigest()
            cached_audio = os.path.join(_TTS_CACHE_DIR, f"{cache_key}.mp3")
            if not os.path.isfile(cached_audio) or os.path.getsize(cached_audio) < 100:
                try:
                    import edge_tts
                    communicate = edge_tts.Communicate(phrase, voice, rate=rate)
                    asyncio.run(communicate.save(cached_audio))
                except Exception:
                    pass
    threading.Thread(target=_worker, daemon=True, name="TTSPrewarm").start()


def init_tts_engine() -> Optional[pyttsx3.Engine]:
    """Initializes offline pyttsx3 SAPI5 speech synthesis driver."""
    _prewarm_tts_cache()
    try:
        import pythoncom
        pythoncom.CoInitialize()
        engine = pyttsx3.init()
        voices = engine.getProperty("voices")
        female_voice = next((v for v in voices if "zira" in v.name.lower() or "female" in v.name.lower()), None)
        if female_voice:
            engine.setProperty("voice", female_voice.id)
        elif len(voices) > 1:
            engine.setProperty("voice", voices[1].id)
        engine.setProperty("rate", 190)
        engine.setProperty("volume", 1.0)
        return engine
    except Exception as err:
        logger.debug("Local pyttsx3 SAPI5 init notice: %s", err)
        return None


def _play_mp3_native(filepath: str) -> None:
    """Streams synthesized MP3 audio via Windows MCI multimedia driver."""
    alias = f"veera_voice_{os.getpid()}_{int(time.time()*1000)}"
    try:
        mci = ctypes.windll.winmm.mciSendStringW
        mci(f'open "{filepath}" type mpegvideo alias {alias}', None, 0, None)
        mci(f"play {alias} wait", None, 0, None)
        mci(f"close {alias}", None, 0, None)
    except Exception as err:
        logger.debug("MCI playback exception: %s", err)


def _speak_local(text: str, engine: Optional[pyttsx3.Engine] = None) -> bool:
    """Executes immediate synchronous speech using Windows native SAPI5."""
    try:
        import pythoncom
        import win32com.client
        pythoncom.CoInitialize()
        try:
            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            for v in speaker.GetVoices():
                if "zira" in v.GetDescription().lower() or "female" in v.GetDescription().lower():
                    speaker.Voice = v
                    break
            speaker.Rate = 2
            speaker.Speak(text)
            return True
        finally:
            pythoncom.CoUninitialize()
    except Exception:
        pass
    try:
        eng = engine or pyttsx3.init()
        eng.setProperty("rate", 190)
        eng.say(text)
        eng.runAndWait()
        return True
    except Exception as err:
        logger.error("Local SAPI5 playback failure: %s", err)
        return False


def _speak_neural(text: str, voice: str = "en-US-AriaNeural", rate: str = "+15%") -> bool:
    """Synthesizes speech via Edge-TTS with audio caching and direct playback."""
    try:
        cache_key = hashlib.md5(f"{text}_{voice}_{rate}".encode("utf-8")).hexdigest()
        cached_audio = os.path.join(_TTS_CACHE_DIR, f"{cache_key}.mp3")
        if os.path.isfile(cached_audio) and os.path.getsize(cached_audio) > 100:
            _play_mp3_native(cached_audio)
            return True

        import edge_tts

        async def _synth() -> None:
            communicate = edge_tts.Communicate(text, voice, rate=rate)
            await asyncio.wait_for(communicate.save(cached_audio), timeout=5.0)

        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(_synth())
            loop.close()
        except Exception:
            asyncio.run(_synth())

        if os.path.isfile(cached_audio) and os.path.getsize(cached_audio) > 100:
            _play_mp3_native(cached_audio)
            return True
        return False
    except Exception as err:
        logger.debug("Neural Edge-TTS fallback: %s", err)
        return False


def speak(engine: Optional[pyttsx3.Engine], text: str) -> None:
    """Renders text to audio output with zero-lag fallback and acoustic settling."""
    try:
        print(f"  🔊  Veera: {text}")
        cfg = load_audio_config()
        use_edge = cfg.get("tts_engine", "edge-tts") == "edge-tts"
        voice = cfg.get("voice", "en-US-AriaNeural")
        rate = cfg.get("speech_rate", "+15%")
        if re.search(r"[\u0600-\u06FF]", text):
            voice = "ur-PK-UzmaNeural"

        spoken = False
        if use_edge:
            spoken = _speak_neural(text, voice=voice, rate=rate)
        if not spoken:
            _speak_local(text, engine)
        time.sleep(0.08)
    except Exception as err:
        logger.error("Synthesis pipeline exception: %s", err)


def play_chime() -> None:
    """Emits an auditory wake chime."""
    try:
        import winsound
        winsound.MessageBeep(winsound.MB_OK)
    except Exception:
        pass
