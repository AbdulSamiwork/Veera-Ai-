"""
Dashboard Background Voice Interaction Worker.

Manages peripheral initialization, standby wake-phrase detection, and active turn sessions.
"""

from __future__ import annotations

import logging
import threading
import time
from typing import Any, Callable

import speech_recognition as sr

from veera.core.audio_engine import init_tts_engine, listen, play_chime, speak
from veera.core.commands import (
    extract_wake_word,
    handle_command,
    is_exit_command,
    is_sleep_command,
)

logger = logging.getLogger("veera.ui.voice_worker")


class VoiceWorker:
    """Coordinates background voice listening and speech recognition for the dashboard."""

    def __init__(
        self,
        set_status: Callable[[str, str], None],
        log_message: Callable[[str, str], None],
        is_running: Callable[[], bool],
        on_wake: Optional[Callable[[], None]] = None,
    ) -> None:
        self.set_status = set_status
        self.log_message = log_message
        self.is_running = is_running
        self.on_wake = on_wake
        self.manual_trigger: bool = False
        self.tts: Any = None
        self.recognizer: Any = None
        self.mic: Any = None

    def start(self) -> None:
        """Launches the background voice listener thread."""
        threading.Thread(target=self._run_loop, daemon=True, name="VeeraVoiceWorker").start()

    def trigger_manual_listen(self) -> None:
        """Signals active voice listening without requiring wake phrase."""
        self.manual_trigger = True
        if self.on_wake:
            self.on_wake()

    def process_command(self, cmd: str) -> None:
        """Executes a command string through intent dispatcher and speaks the response."""
        try:
            self.set_status("PROCESSING", f"Executing: {cmd[:30]}...")
            _, clean_cmd = extract_wake_word(cmd)
            response = handle_command(clean_cmd if clean_cmd else cmd)
            self.log_message("FRIDAY", response)
            self.set_status("SPEAKING", "Transmitting response...")
            if self.tts:
                speak(self.tts, response)
        except Exception as exc:
            self.log_message("SYSTEM", f"Notice: {exc}")
        finally:
            if self.recognizer:
                self.recognizer.energy_threshold = 150
                self.recognizer.dynamic_energy_threshold = False
            self.set_status("STANDBY", "Say 'Friday' or 'Veera' to activate")

    def _run_loop(self) -> None:
        try:
            import win32api, win32process
            win32process.SetThreadPriority(win32api.GetCurrentThread(), win32process.THREAD_PRIORITY_ABOVE_NORMAL)
        except Exception:
            pass

        try:
            self.set_status("PROCESSING", "Calibrating peripherals...")
            self.tts = init_tts_engine()
            self.recognizer = sr.Recognizer()
            self.recognizer.dynamic_energy_threshold = False
            self.recognizer.energy_threshold = 150
            self.recognizer.pause_threshold = 0.40
            self.recognizer.non_speaking_duration = 0.22
            self.recognizer.phrase_threshold = 0.12
            self.mic = sr.Microphone()
            with self.mic as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.8)
                if self.recognizer.energy_threshold > 420 or self.recognizer.energy_threshold < 100:
                    self.recognizer.energy_threshold = 150
            self.set_status("STANDBY", "Say 'Friday' or 'Veera' to activate")
        except Exception as exc:
            self.log_message("SYSTEM", f"Init warning: {exc}")
            self.set_status("STANDBY", "Text mode active")

        if not self.mic or not self.recognizer:
            return

        with self.mic as live_source:
            while self.is_running():
                if self.manual_trigger:
                    self.manual_trigger = False
                    self._handle_active_interaction(live_source)
                    continue

                try:
                    heard = listen(self.recognizer, live_source, timeout=None, phrase_time_limit=10.0, silent=True)
                    if not heard:
                        continue
                    if is_exit_command(heard) or is_sleep_command(heard):
                        self.log_message("BOSS", heard)
                        self.set_status("SPEAKING", "Entering standby...")
                        speak(self.tts, "Entering standby mode, Boss. Call me anytime.")
                        self.set_status("STANDBY", "Say 'Friday' or 'Veera' to activate")
                        continue
                    has_wake, immediate_cmd = extract_wake_word(heard)
                    if has_wake:
                        if self.on_wake:
                            self.on_wake()
                        play_chime()
                        self.log_message("BOSS", heard)
                        if immediate_cmd:
                            self.process_command(immediate_cmd)
                        else:
                            self.set_status("SPEAKING", "Ready for instruction...")
                            speak(self.tts, "Yes Boss?")
                        self._handle_active_interaction(live_source, is_follow_up=bool(immediate_cmd))
                except Exception as exc:
                    logger.debug("Listener cycle notice: %s", exc)
                    time.sleep(0.1)

    def _handle_active_interaction(self, source: Any, is_follow_up: bool = False) -> None:
        follow_up = is_follow_up
        while self.is_running():
            try:
                time.sleep(0.08)
                self.set_status("LISTENING", "Listening for your command...")
                user_input = listen(
                    self.recognizer, source, timeout=6.0 if follow_up else 8.0,
                    phrase_time_limit=15.0, silent=False,
                )
                if not user_input:
                    if not follow_up:
                        self.set_status("SPEAKING", "Sleeping...")
                        speak(self.tts, "Going back to sleep, Boss.")
                    break
                self.log_message("BOSS", user_input)
                if is_exit_command(user_input):
                    speak(self.tts, "Allah Hafiz! Have a great day. Take care!")
                    break
                if is_sleep_command(user_input):
                    speak(self.tts, "Going to sleep, Boss. Call me anytime.")
                    break
                _, clean_cmd = extract_wake_word(user_input)
                self.process_command(clean_cmd if clean_cmd else user_input)
                follow_up = True
            except Exception:
                break
        self.set_status("STANDBY", "Say 'Friday' or 'Veera' to activate")
