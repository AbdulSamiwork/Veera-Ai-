"""
Speech-to-Text (STT) and Text-to-Speech (TTS) Processing Engine Facade.

Provides backward-compatible re-exports for audio configurations, synthesis, and transcription.
"""

from __future__ import annotations

from veera.core.audio_config import (
    VOICE_ROSTER,
    load_audio_config,
    save_audio_config,
    set_voice,
    set_speech_rate,
    set_tts_engine,
    list_available_voices,
    get_voice_status,
)
from veera.core.tts_engine import (
    init_tts_engine,
    speak,
    play_chime,
    _speak_local,
    _speak_neural,
    _play_mp3_native,
    _TTS_CACHE_DIR,
)
from veera.core.stt_engine import listen

__all__ = [
    "VOICE_ROSTER",
    "load_audio_config",
    "save_audio_config",
    "set_voice",
    "set_speech_rate",
    "set_tts_engine",
    "list_available_voices",
    "get_voice_status",
    "init_tts_engine",
    "speak",
    "play_chime",
    "listen",
    "_speak_local",
    "_speak_neural",
    "_play_mp3_native",
    "_TTS_CACHE_DIR",
]
