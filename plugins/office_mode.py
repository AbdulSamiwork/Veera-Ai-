"""
office_mode.py
~~~~~~~~~~~~~~

Workstation and productivity protocol plugin for Friday / Veera Voice Assistant.
"""

from __future__ import annotations

import webbrowser
from veera.utils.plugin_manager import FridayPlugin
from veera.services.system_controls import set_volume


class OfficeModePlugin(FridayPlugin):
    """Prepares workstation environment for maximum focus and productivity."""

    name: str = "Office Mode"
    description: str = "Prepares workstation for work: opens browser, adjusts volume, and launches tools."
    triggers: list[str] = ["office mode", "work mode", "kaam shuru karo", "study mode", "focus protocol"]

    def execute(self, command: str) -> str:
        """Executes the office setup sequence.

        Args:
            command: The triggering command string.

        Returns:
            str: Confirmation summary response.
        """
        # Optimize workstation volume
        set_volume(50)

        # Launch default browser
        webbrowser.open("https://google.com")

        return (
            "Office Mode Engaged, Boss! Browser launched, system volume optimized to 50 percent, "
            "and all systems ready for maximum productivity. Let's get to work!"
        )
