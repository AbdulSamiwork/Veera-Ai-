"""
Cyberpunk Theme Profiles and Runtime Palette Engine.

Provides theme presets, persistence, and dynamic palette swapping across HUD components.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict

from veera.utils.paths import get_config_path

THEMES: Dict[str, Dict[str, str]] = {
    "Jarvis Cyan": {
        "accent": "#00f0ff",
        "accent_glow": "#38bdf8",
        "bg_dark": "#040711",
        "bg_card": "#080f21",
        "bg_card_light": "#0e1a38",
        "border_cyber": "#16274a",
        "text_primary": "#f8fafc",
        "text_muted": "#64748b",
    },
    "Matrix Green": {
        "accent": "#00ff66",
        "accent_glow": "#4ade80",
        "bg_dark": "#020c05",
        "bg_card": "#05180c",
        "bg_card_light": "#0a2916",
        "border_cyber": "#0f381f",
        "text_primary": "#f0fdf4",
        "text_muted": "#4ade80",
    },
    "Neon Amber": {
        "accent": "#fbbf24",
        "accent_glow": "#f59e0b",
        "bg_dark": "#0c0a02",
        "bg_card": "#181405",
        "bg_card_light": "#26200a",
        "border_cyber": "#3d320d",
        "text_primary": "#fffbeb",
        "text_muted": "#d97706",
    },
    "Cyberpunk Pink": {
        "accent": "#f43f5e",
        "accent_glow": "#fb7185",
        "bg_dark": "#0f0408",
        "bg_card": "#1f0912",
        "bg_card_light": "#330e1e",
        "border_cyber": "#471329",
        "text_primary": "#fff1f2",
        "text_muted": "#fda4af",
    },
}


def get_active_theme_name() -> str:
    """Retrieves the active theme profile name from persistent config."""
    config_path = get_config_path("config.json")
    if os.path.isfile(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("theme", "Jarvis Cyan")
        except Exception:
            pass
    return "Jarvis Cyan"


def set_active_theme_name(theme_name: str) -> bool:
    """Persists chosen theme profile name to config.json."""
    if theme_name not in THEMES:
        return False
    config_path = get_config_path("config.json")
    try:
        data: Dict[str, Any] = {}
        if os.path.isfile(config_path):
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)
        data["theme"] = theme_name
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        return True
    except Exception:
        return False


def get_active_palette() -> Dict[str, str]:
    """Returns palette color definitions for current active theme."""
    name = get_active_theme_name()
    return THEMES.get(name, THEMES["Jarvis Cyan"])
