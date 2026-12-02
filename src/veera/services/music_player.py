"""
Audio Media Playback and Spotify Streaming Controller Services Facade.
"""

from __future__ import annotations

from typing import Optional

from veera.services.music_engine import MusicPlayer
from veera.services.music_scanner import (
    VK_MEDIA_NEXT_TRACK,
    VK_MEDIA_PLAY_PAUSE,
    VK_MEDIA_PREV_TRACK,
    VK_MEDIA_STOP,
    _send_media_key,
    scan_local_music,
)

_global_music_player: Optional[MusicPlayer] = None


def get_music_player() -> MusicPlayer:
    """Provides thread-safe access to the singleton MusicPlayer instance."""
    global _global_music_player
    if _global_music_player is None:
        _global_music_player = MusicPlayer()
    return _global_music_player


__all__ = [
    "MusicPlayer",
    "get_music_player",
    "scan_local_music",
    "_send_media_key",
    "VK_MEDIA_NEXT_TRACK",
    "VK_MEDIA_PREV_TRACK",
    "VK_MEDIA_STOP",
    "VK_MEDIA_PLAY_PAUSE",
]
