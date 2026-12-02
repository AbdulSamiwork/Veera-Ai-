"""
main.py
~~~~~~~

Root application bootstrap launcher for the Veera / Friday Voice Assistant.

This module resolves runtime dependencies, configures the module search path
to load from the modular `src` distribution, and dispatches control to the
primary CLI runtime engine (`veera.main`).

Usage:
    python main.py          # Launch CLI Standby Wake-Word Engine
    python main.py --gui    # Launch Futuristic Holographic HUD Dashboard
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

from veera.main import boot, handle_active_session, main, run_cli

__all__ = ["boot", "handle_active_session", "main", "run_cli"]

if __name__ == "__main__":
    main()
