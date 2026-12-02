"""
CLI Audio Peripherals Initialization and Multi-Turn Active Session Handler.
"""

from __future__ import annotations

import logging
import sys
from typing import Any, Tuple

import speech_recognition as sr

from veera.core.audio_engine import init_tts_engine, listen, speak
from veera.core.commands import (
    extract_wake_word,
    handle_command,
    is_exit_command,
    is_sleep_command,
)

logger = logging.getLogger("veera.cli_session")

ASSISTANT_NAME: str = "Friday"
GREETING: str = "Boss. What can I do for you?"
FAREWELL: str = "Allah Hafiz! Have a great day. Take care!"
SLEEP_ACK: str = "Going to sleep, Boss. Call me anytime."


def boot() -> Tuple[Any, sr.Recognizer, sr.Microphone]:
    """Initialize audio peripherals and speech synthesis engines."""
    print("=" * 60)
    print(f"   🚀  {ASSISTANT_NAME} Voice Assistant — Starting Up")
    print("   🎙️   Wake Word: 'Hey Friday' / 'Friday' / 'Suno Friday' / 'Hey Veera'")
    print("=" * 60)

    print("  ⏳  Initializing Text-to-Speech engine...")
    tts = init_tts_engine()
    print("  ✅  TTS engine initialized.")

    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 150
    recognizer.dynamic_energy_threshold = False
    recognizer.pause_threshold = 0.40
    recognizer.non_speaking_duration = 0.22
    recognizer.phrase_threshold = 0.12

    try:
        mic = sr.Microphone()
        with mic as source:
            print("  ⏳  Calibrating for ambient acoustic profile...")
            recognizer.adjust_for_ambient_noise(source, duration=0.6)
            if recognizer.energy_threshold > 420 or recognizer.energy_threshold < 100:
                recognizer.energy_threshold = 150
        print("  ✅  Microphone calibrated and ready.")
    except OSError as exc:
        logger.critical("Microphone subsystem failure: %s", exc)
        print(f"\n  ❌  Microphone error: {exc}")
        print("     Please verify audio device connections and permissions.")
        sys.exit(1)

    return tts, recognizer, mic


def handle_active_session(
    tts: Any,
    recognizer: sr.Recognizer,
    mic: sr.Microphone,
    is_follow_up: bool = False,
) -> bool:
    """Execute a continuous multi-turn active voice command session."""
    follow_up = is_follow_up
    while True:
        if follow_up:
            print("\n  ⚡  [FOLLOW-UP] Listening for next command... (Say command or 'so jao')")
        else:
            print("\n  ⚡  [ACTIVE] Listening for your command...")

        user_input = listen(
            recognizer,
            mic,
            timeout=6.0 if follow_up else 8.0,
            phrase_time_limit=10.0,
            silent=False,
        )

        if not user_input:
            if not follow_up:
                speak(tts, "Going back to sleep, Boss.")
            break

        if is_exit_command(user_input):
            speak(tts, FAREWELL)
            print(f"\n  👋  {ASSISTANT_NAME} shutting down. Goodbye!\n")
            return False

        if is_sleep_command(user_input):
            speak(tts, SLEEP_ACK)
            break

        _, clean_cmd = extract_wake_word(user_input)
        target_cmd = clean_cmd if clean_cmd else user_input

        try:
            response = handle_command(target_cmd)
            speak(tts, response)
        except Exception as exc:
            logger.error("Command execution error: %s", exc, exc_info=True)
            print(f"  ⚠  Command error: {exc}")
            speak(tts, "Sorry Boss, I ran into an issue with that command.")

        follow_up = True

    return True
