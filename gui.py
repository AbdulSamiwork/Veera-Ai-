"""
gui.py
~~~~~~

Root graphical user interface launcher for the Veera / Friday Voice Assistant.

Resolves package paths and boots the CustomTkinter Holographic Arc Reactor
HUD Dashboard (`veera.ui.dashboard`).

Usage:
    python gui.py
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure 'src' and project root are registered in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(1, str(PROJECT_ROOT))

from veera.ui.dashboard import FridayDashboard, launch_gui

__all__ = ["FridayDashboard", "launch_gui"]


def main() -> None:
    """Entry point for GUI execution."""
    launch_gui()


if __name__ == "__main__":
    main()
