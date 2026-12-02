"""
Multimodal Vision Perception - Screen and Active Window Bitmap Capture.
"""

from __future__ import annotations

import io
import json
import logging
import os
from typing import Optional

from veera.utils.paths import get_config_path

logger = logging.getLogger("veera.agents.vision.capture")


def load_gemini_key() -> str:
    """Extracts the Google Gemini API key from environment or config storage."""
    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key

    config_path = get_config_path("config.json")
    try:
        with open(config_path, "r", encoding="utf-8") as file:
            config = json.load(file)
            return config.get("gemini_api_key", "").strip()
    except (OSError, json.JSONDecodeError):
        return ""


def capture_screen() -> Optional[bytes]:
    """Captures the primary monitor desktop as PNG byte buffer."""
    try:
        from PIL import ImageGrab
        screenshot = ImageGrab.grab()
        buffer = io.BytesIO()
        screenshot.save(buffer, format="PNG")
        return buffer.getvalue()
    except Exception as err:
        logger.debug("PIL ImageGrab capture failed: %s", err)

    try:
        import mss
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            raw_shot = sct.grab(monitor)
            from PIL import Image
            img = Image.frombytes("RGB", raw_shot.size, raw_shot.rgb)
            buffer = io.BytesIO()
            img.save(buffer, format="PNG")
            return buffer.getvalue()
    except Exception as err:
        logger.error("MSS screen capture fallback failed: %s", err)
        return None


def capture_active_window() -> Optional[bytes]:
    """Captures only the bounding box coordinates of the foreground window."""
    try:
        from PIL import ImageGrab
        import win32gui
        hwnd = win32gui.GetForegroundWindow()
        rect = win32gui.GetWindowRect(hwnd)
        img = ImageGrab.grab(bbox=rect)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        return buffer.getvalue()
    except Exception:
        return capture_screen()
