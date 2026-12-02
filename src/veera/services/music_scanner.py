"""
Audio Track Filesystem Indexer and Media Key Simulator.
"""

from __future__ import annotations

import ctypes
import os
import re
import time
from typing import Dict, List

from veera.utils.paths import PROJECT_ROOT

_MCI = ctypes.windll.winmm.mciSendStringW
VK_MEDIA_NEXT_TRACK: int = 0xB0
VK_MEDIA_PREV_TRACK: int = 0xB1
VK_MEDIA_STOP: int = 0xB2
VK_MEDIA_PLAY_PAUSE: int = 0xB3


def _send_media_key(vk_code: int) -> None:
    ctypes.windll.user32.keybd_event(vk_code, 0, 0, 0)
    time.sleep(0.04)
    ctypes.windll.user32.keybd_event(vk_code, 0, 2, 0)


def scan_local_music() -> List[Dict[str, str]]:
    """Indexes audio files across standard user music directories and project roots."""
    tracks: List[Dict[str, str]] = []
    supported_exts = {".mp3", ".wav", ".wma", ".m4a", ".aac", ".flac", ".ogg"}
    search_dirs = [
        os.path.join(os.path.expanduser("~"), "Music"),
        os.path.join(os.path.expanduser("~"), "Downloads"),
        str(PROJECT_ROOT / "music"),
    ]

    for directory in search_dirs:
        if not os.path.isdir(directory):
            continue
        try:
            for root, _, files in os.walk(directory):
                for filename in files:
                    _, ext = os.path.splitext(filename)
                    if ext.lower() in supported_exts:
                        title = os.path.splitext(filename)[0]
                        tracks.append({
                            "title": re.sub(r"[_\-]+", " ", title).strip(),
                            "filename": filename,
                            "path": os.path.join(root, filename),
                        })
        except Exception:
            pass

    seen = set()
    deduped: List[Dict[str, str]] = []
    for track in tracks:
        if track["path"] not in seen:
            seen.add(track["path"])
            deduped.append(track)
    return deduped
