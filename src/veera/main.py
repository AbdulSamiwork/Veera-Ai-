"""
Production command-line entry point for the Veera / Friday Voice Assistant runtime.
"""

from __future__ import annotations

import logging
import sys

from veera.cli_session import (
    ASSISTANT_NAME,
    FAREWELL,
    GREETING,
    boot,
    handle_active_session,
)
from veera.core.audio_engine import listen, play_chime, speak
from veera.core.commands import extract_wake_word, handle_command, is_exit_command

logger = logging.getLogger("veera.main")

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def run_cli() -> None:
    """Run the primary Standby wake-word listener loop."""
    tts, recognizer, mic = boot()
    speak(tts, GREETING)
    print(f"\n💤  [STANDBY] {ASSISTANT_NAME} is resting. Say 'Hey Friday' or 'Hey Veera' to activate...")

    try:
        from veera.services.sentinel import get_sentinel
        sentinel = get_sentinel()
        sentinel.register_callback(lambda ev_type, msg: print(f"\n  🛡️  [{ev_type}] {msg}"))
        sentinel.start()
    except Exception:
        pass

    with mic as source:
        while True:
            heard = listen(recognizer, source, timeout=None, phrase_time_limit=2.6, silent=True)
            if not heard:
                continue

            try:
                if is_exit_command(heard):
                    speak(tts, FAREWELL)
                    print(f"\n  👋  {ASSISTANT_NAME} shutting down. Goodbye!\n")
                    break

                has_wake, immediate_cmd = extract_wake_word(heard)
                if has_wake:
                    play_chime()
                    if immediate_cmd:
                        print(f"\n  ⚡  [ONE-SHOT] Wake word + command: '{immediate_cmd}'")
                        if is_exit_command(immediate_cmd):
                            speak(tts, FAREWELL)
                            break
                        try:
                            response = handle_command(immediate_cmd)
                            speak(tts, response)
                            keep_running = handle_active_session(tts, recognizer, source, is_follow_up=True)
                            if not keep_running:
                                break
                        except Exception as cmd_exc:
                            logger.error("One-shot command error: %s", cmd_exc, exc_info=True)
                            print(f"  ⚠  Command error: {cmd_exc}")
                            speak(tts, "Sorry Boss, I ran into an issue with that command.")
                    else:
                        print("\n  ⚡  Wake word detected!")
                        speak(tts, "Yes Boss?")
                        try:
                            keep_running = handle_active_session(tts, recognizer, source, is_follow_up=False)
                            if not keep_running:
                                break
                        except Exception as act_exc:
                            logger.error("Active session error: %s", act_exc, exc_info=True)
                            print(f"  ⚠  Session error: {act_exc}")

                    # ── Reset recognizer to standby-optimized wake-word detection ──
                    recognizer.energy_threshold = 150
                    recognizer.dynamic_energy_threshold = False
                    recognizer.pause_threshold = 0.40
                    print(f"\n💤  [STANDBY] {ASSISTANT_NAME} is resting. Say 'Hey Friday' or 'Hey Veera' to activate...")
            except Exception as loop_exc:
                recognizer.energy_threshold = 150
                recognizer.dynamic_energy_threshold = False
                logger.error("Standby loop exception: %s", loop_exc, exc_info=True)
                print(f"  ⚠  Standby recovered: {loop_exc}")


def main() -> None:
    """Entry point dispatcher supporting both CLI and GUI launch flags."""
    if "--gui" in sys.argv:
        from veera.ui.dashboard import launch_gui
        launch_gui()
    else:
        run_cli()


if __name__ == "__main__":
    main()
