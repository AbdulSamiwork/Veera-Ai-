"""
Multimodal Vision Perception and Screen Intelligence Agent Facade.
"""

from __future__ import annotations

from veera.agents.vision_analyzer import (
    analyze_active_window,
    analyze_image_file,
    analyze_screen,
    debug_screen_error,
    query_gemini_vision as _query_gemini_vision,
    read_screen_document,
)
from veera.agents.vision_capture import (
    capture_active_window,
    capture_screen,
    load_gemini_key as _load_gemini_key,
)

__all__ = [
    "_load_gemini_key",
    "capture_screen",
    "capture_active_window",
    "_query_gemini_vision",
    "analyze_screen",
    "analyze_active_window",
    "debug_screen_error",
    "read_screen_document",
    "analyze_image_file",
]
