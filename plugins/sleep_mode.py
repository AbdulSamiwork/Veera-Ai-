"""
sleep_mode.py
~~~~~~~~~~~~~

Nighttime and bedtime protocol plugin for Friday / Veera Voice Assistant.
"""

from __future__ import annotations

from veera.utils.plugin_manager import FridayPlugin
from veera.services.system_controls import set_brightness, set_volume
from veera.services.music_player import get_music_player


class SleepModePlugin(FridayPlugin):
    """Prepares the PC for sleep by dimming display and muting active media."""

    name: str = "Sleep Mode"
    description: str = "Prepares PC for sleep: dims screen, stops media, and minimizes volume."
    triggers: list[str] = ["sleep mode", "night mode", "raat ho gayi", "bedtime", "good night"]

    def execute(self, command: str) -> str:
        """Executes the nighttime protocol sequence.

        Args:
            command: The triggering command string.

        Returns:
            str: Farewell response.
        """
        # Halt active media playback
        player = get_music_player()
        player.stop()

        # Dim brightness to 15% and volume to 20%
        try:
            set_brightness(15)
        except Exception:
            pass
        set_volume(20)

        return (
            "Sleep Mode Activated, Boss. Music stopped, screen dimmed to 15 percent, "
            "and audio minimized. Allah Hafiz Boss, have a restful sleep and sweet dreams!"
        )
