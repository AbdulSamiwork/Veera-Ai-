"""
Media Playback, Web Automation, and Chrono-Timer Services Facade.

Provides backward-compatible re-exports for multimedia controls and desktop shortcuts.
"""

from __future__ import annotations

from veera.services.media_keys import (
    media_play_pause,
    media_next,
    media_previous,
    media_stop,
    play_on_youtube,
    open_youtube,
    get_current_time,
    get_current_date,
    get_day,
)
from veera.services.media_shortcuts import (
    set_timer,
    parse_timer_duration,
    open_whatsapp,
    send_whatsapp_message,
    save_note,
    open_website,
    WEBSITE_REGISTRY,
)

__all__ = [
    "media_play_pause",
    "media_next",
    "media_previous",
    "media_stop",
    "play_on_youtube",
    "open_youtube",
    "get_current_time",
    "get_current_date",
    "get_day",
    "set_timer",
    "parse_timer_duration",
    "open_whatsapp",
    "send_whatsapp_message",
    "save_note",
    "open_website",
    "WEBSITE_REGISTRY",
]
