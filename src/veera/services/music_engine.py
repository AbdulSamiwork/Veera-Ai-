"""
Core Audio Playback Engine and Media Session Controller.
"""

from __future__ import annotations

import logging
import os
import random
import threading
import urllib.parse
import webbrowser
from typing import Any, Dict, List, Optional

from veera.services.music_scanner import (
    _MCI,
    VK_MEDIA_NEXT_TRACK,
    VK_MEDIA_PLAY_PAUSE,
    VK_MEDIA_PREV_TRACK,
    VK_MEDIA_STOP,
    _send_media_key,
    scan_local_music,
)

logger = logging.getLogger("veera.services.music")


class MusicPlayer:
    """Unified controller coordinating offline local file playback and Spotify streaming."""

    _instance: Optional[MusicPlayer] = None
    _alias: str = "veera_internal_audio"

    def __new__(cls, *args: Any, **kwargs: Any) -> MusicPlayer:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if getattr(self, "_initialized", False):
            return
        self._initialized = True
        self.library: List[Dict[str, str]] = []
        self.queue: List[Dict[str, str]] = []
        self.current_index: int = -1
        self.current_track: Optional[Dict[str, str]] = None
        self.current_source: str = "Idle"
        self.is_playing: bool = False
        self.is_paused: bool = False
        self._lock = threading.RLock()
        self.scan_library()

    def scan_library(self) -> List[Dict[str, str]]:
        self.library = scan_local_music()
        return self.library

    def _mci_cmd(self, cmd: str) -> int:
        return _MCI(cmd, None, 0, None)

    def _stop_mci(self) -> None:
        self._mci_cmd(f"stop {self._alias}")
        self._mci_cmd(f"close {self._alias}")

    def play_file(self, filepath: str, title: str = "") -> bool:
        if not os.path.isfile(filepath):
            return False
        with self._lock:
            self._stop_mci()
            open_res = self._mci_cmd(f'open "{filepath}" type mpegvideo alias {self._alias}')
            if open_res != 0:
                open_res = self._mci_cmd(f'open "{filepath}" alias {self._alias}')
            if open_res == 0:
                self._mci_cmd(f"play {self._alias}")
                self.is_playing, self.is_paused = True, False
                self.current_source = "Local"
                self.current_track = {
                    "title": title or os.path.splitext(os.path.basename(filepath))[0],
                    "path": filepath,
                }
                return True
        return False

    def play_local(self, query: str = "") -> str:
        if not self.library:
            self.scan_library()
        if not query.strip():
            if self.is_paused:
                return self.resume()
            if self.library and self.play_file(self.library[0]["path"], self.library[0]["title"]):
                return f"Playing '{self.library[0]['title']}' from your music library, Boss."
            return "Boss, no local audio tracks were discovered in your Music directory."

        target = query.lower().strip()
        matched = [
            t for t in self.library
            if target in t["title"].lower() or all(w in t["title"].lower() for w in target.split())
        ]
        if matched and self.play_file(matched[0]["path"], matched[0]["title"]):
            return f"Playing '{matched[0]['title']}' for you, Boss."
        return f"Boss, I couldn't locate '{query}' in your local collection."

    def pause(self) -> str:
        if self.current_source == "Local" and self.is_playing:
            self._mci_cmd(f"pause {self._alias}")
        else:
            _send_media_key(VK_MEDIA_PLAY_PAUSE)
        self.is_paused = True
        return "Playback paused, Boss."

    def resume(self) -> str:
        if self.current_source == "Local" and self.is_paused:
            self._mci_cmd(f"resume {self._alias}")
            name = self.current_track.get("title", "music") if self.current_track else "music"
            self.is_paused = False
            return f"Resumed '{name}', Boss."
        _send_media_key(VK_MEDIA_PLAY_PAUSE)
        self.is_paused = False
        return "Playback resumed, Boss."

    def stop(self) -> str:
        with self._lock:
            self._stop_mci()
            self.is_playing, self.is_paused = False, False
            self.current_source = "Idle"
            self.current_track = None
        _send_media_key(VK_MEDIA_STOP)
        return "Playback stopped, Boss."

    def next_track(self) -> str:
        if self.current_source == "Local" and self.library:
            self.current_index = (self.current_index + 1) % len(self.library)
            track = self.library[self.current_index]
            self.play_file(track["path"], track["title"])
            return f"Playing next track: '{track['title']}', Boss."
        _send_media_key(VK_MEDIA_NEXT_TRACK)
        return "Playing next track, Boss."

    def previous_track(self) -> str:
        if self.current_source == "Local" and self.library:
            self.current_index = (self.current_index - 1) % len(self.library)
            track = self.library[self.current_index]
            self.play_file(track["path"], track["title"])
            return f"Playing previous track: '{track['title']}', Boss."
        _send_media_key(VK_MEDIA_PREV_TRACK)
        return "Playing previous track, Boss."

    def shuffle_library(self) -> str:
        if not self.library:
            self.scan_library()
        if not self.library:
            return "Boss, your music collection is empty."
        random.shuffle(self.library)
        self.current_index = 0
        track = self.library[0]
        self.play_file(track["path"], track["title"])
        return f"Playlist shuffled Boss. Now playing '{track['title']}'."

    def list_local_library(self, limit: int = 6) -> str:
        if not self.library:
            self.scan_library()
        if not self.library:
            return "Boss, your local library currently contains zero tracks."
        items = [t["title"] for t in self.library[:limit]]
        return f"Boss, you have {len(self.library)} song(s) on file: {', '.join(items)}."

    def get_now_playing(self) -> str:
        if self.current_source == "Local" and self.current_track:
            status = "Paused" if self.is_paused else "Playing"
            return f"Boss, currently {status} locally: '{self.current_track['title']}'."
        if self.current_source == "Spotify" and self.current_track:
            return f"Boss, streaming via Spotify: '{self.current_track['title']}'."
        return "Boss, no audio stream is actively playing."

    def play_spotify(self, query: str) -> str:
        cleaned = query.strip() or "Top Hits"
        encoded = urllib.parse.quote(cleaned)
        spotify_uri = f"spotify:search:{encoded}"
        web_url = f"https://open.spotify.com/search/{encoded}"
        opened = False
        try:
            os.startfile(spotify_uri)
            opened = True
        except Exception:
            pass
        if not opened:
            try:
                webbrowser.open(web_url)
                opened = True
            except Exception as err:
                logger.error("Failed opening Spotify: %s", err)
                return f"Boss, failed to open Spotify: {err}"
        self.current_source = "Spotify"
        self.current_track = {"title": cleaned, "path": web_url}
        self.is_playing, self.is_paused = True, False
        return f"Opening '{cleaned}' on Spotify for you, Boss."
