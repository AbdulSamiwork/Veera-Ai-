"""
Media, Entertainment, and Smart Shortcuts Router.

Routes YouTube streaming, keyboard playback keys, music library, date/time, timers, and WhatsApp.
"""

from __future__ import annotations

import re

from veera.services.media_controls import (
    media_play_pause, media_next, media_previous, media_stop,
    play_on_youtube, open_youtube,
    get_current_time, get_current_date, get_day,
    set_timer, parse_timer_duration,
    open_whatsapp, send_whatsapp_message,
    save_note, open_website,
)
from veera.services.music_player import get_music_player


def _handle_media_and_smart_command(text: str) -> str | None:
    """Check for Media Controls, YouTube, Time/Date, Timer, Notes, and Smart shortcuts."""
    norm = text.lower().strip()

    # YouTube Direct Opening & Urdu Detection
    if (
        re.search(r"\b(?:open\s+youtube|youtube\s+kholo|open\s+yt|youtube\s+open|youtube\s+chalao|youtube\s+kholna|یوٹیوب\s*کھولو|یوتوب\s*کھولو)\b", norm)
        or norm in ("youtube", "yt", "utube", "یوٹیوب", "یوتوب", "یو ٹیوب")
    ):
        return open_youtube()

    # YouTube Playback
    m_yt1 = re.search(r"(?:play|chalao|bajao|sunao|چلاؤ|بجاؤ)\s+(.+?)\s+(?:on|in|pe|par|پہ|پر|میں)\s+(?:youtube|یوٹیوب|یوتوب)", norm)
    if m_yt1:
        return play_on_youtube(m_yt1.group(1).strip())

    m_yt2 = re.search(r"(?:youtube|یوٹیوب|یوتوب)\s+(?:pe|par|me|mein|پہ|پر|میں)\s+(.+?)(?:\s+(?:play|chalao|bajao|sunao|چلاؤ|بجاؤ))?$", norm)
    if m_yt2 and m_yt2.group(1).strip() not in ("kholo", "open", "کھولو"):
        return play_on_youtube(m_yt2.group(1).strip())

    m_yt3 = re.search(r"(?:play|search)\s+(?:on\s+)?(?:youtube|یوٹیوب|یوتوب)\s+(.+)", norm)
    if m_yt3:
        return play_on_youtube(m_yt3.group(1).strip())

    # Media Playback Keys
    if re.search(r"\b(?:next track|next song|next video|agla gaana|agla song|skip song|skip track|next gaana)\b", norm) or norm in ("next", "skip"):
        return media_next()

    if re.search(r"\b(?:previous track|prev track|previous song|pichla gaana|back track|pichla song)\b", norm) or norm in ("previous", "prev", "back track"):
        return media_previous()

    if re.search(r"\b(?:stop music|stop song|stop media|gaana band|music band|media stop)\b", norm):
        return media_stop()

    if norm in (
        "pause", "play", "resume", "play pause", "pause play",
        "pause music", "pause song", "pause video", "pause media",
        "play music", "play song", "play video", "play media",
        "resume music", "resume song", "media play", "media pause",
        "gaana roko", "video roko", "pause karo", "play karo",
        "chalao", "roko", "ruk jao",
    ):
        return media_play_pause()

    # Date, Time & Day
    if re.search(r"\b(?:what time|time is it|kya time|time kya|current time|waqt kya|kya waqt)\b", norm) or norm in ("time", "waqt", "time batao"):
        return get_current_time()

    if re.search(r"\b(?:what date|what is the date|today'?s date|aaj kya date|date kya|current date|aaj ki date)\b", norm) or norm in ("date", "aaj ki tareekh", "date batao"):
        return get_current_date()

    if re.search(r"\b(?:what day|which day|aaj konsa din|aaj kya din|din konsa)\b", norm) or norm in ("day", "aaj ka din", "din batao"):
        return get_day()

    # Timer
    if re.search(r"\b(?:set\s+(?:a\s+)?timer|timer lagao|timer set|start\s+(?:a\s+)?timer)\b", norm) or (norm.startswith("timer ") and any(c.isdigit() for c in norm)):
        duration = parse_timer_duration(norm)
        return set_timer(duration) if duration else "Boss, please specify how long to set the timer for, like 5 minutes."

    # Notes
    m_note = re.search(r"^(?:take\s+(?:a\s+)?note|note\s+down|save\s+note|likho|note\s+karo)\s*(?::|that)?\s*(.+)", norm)
    if m_note and m_note.group(1).strip():
        return save_note(m_note.group(1).strip())

    # WhatsApp
    m_wa = re.search(r"(?:send|bhejo)\s+(?:whatsapp|msg|message)\s+(?:to\s+)?([+\d]{7,15})\s*(?:that|message|msg|ke)?\s*(.+)", norm)
    if m_wa:
        return send_whatsapp_message(m_wa.group(1).strip(), m_wa.group(2).strip())

    if re.search(r"\b(?:open whatsapp|whatsapp kholo|whatsapp open)\b", norm) or norm == "whatsapp":
        return open_whatsapp()

    # Website Shortcuts
    m_site = re.search(r"^(?:open|kholo|chalu karo)\s+(.+)", norm)
    if m_site:
        site_res = open_website(m_site.group(1).strip())
        if site_res:
            return site_res

    return None


def _handle_music_command(text: str) -> str | None:
    """Match music playback intents: local offline music, Spotify streaming, queue, and playback keys."""
    norm = text.lower().strip()
    player = get_music_player()

    # Spotify
    m_spotify = re.search(r"(?:spotify\s*(?:pe|par)?\s*(?:gaana\s*bajao|play|chalao|kholo)?|play\s+(?:on\s+)?spotify)\s*(.+)?", norm)
    if "spotify" in norm:
        query = re.sub(r"\b(?:gaana|song|bajao|chalao|kholo|play)\b", "", m_spotify.group(1).strip()).strip() if (m_spotify and m_spotify.group(1)) else ""
        return player.play_spotify(query)

    if re.search(r"\b(?:what\s*song\s*is\s*playing|now\s*playing|ye\s*konsa\s*gaana|konsa\s*gaana\s*chal\s*raha)\b", norm):
        return player.get_now_playing()

    if re.search(r"\b(?:music\s*library|list\s*songs?|local\s*songs?|konsay\s*gaanay\s*hain)\b", norm):
        return player.list_local_library()

    if re.search(r"\b(?:shuffle\s*(?:songs?|playlist|music)|music\s*shuffle\s*karo)\b", norm):
        return player.shuffle_library()

    if re.search(r"\b(?:pause\s*music|music\s*pause|gaana\s*(?:rok(?:o)?|pause)|song\s*pause)\b", norm):
        return player.pause()

    if re.search(r"\b(?:resume\s*music|music\s*resume|unpause|gaana\s*chalao\s*wapas)\b", norm):
        return player.resume()

    if re.search(r"\b(?:stop\s*music|music\s*stop|gaana\s*band\s*karo)\b", norm):
        return player.stop()

    if re.search(r"\b(?:next\s*(?:song|track)|agla\s*gaana|agla\s*track)\b", norm):
        return player.next_track()

    if re.search(r"\b(?:previous\s*(?:song|track)|prev\s*song|pichla\s*gaana|pichla\s*track)\b", norm):
        return player.previous_track()

    m_local = re.search(r"(?:offline\s*(?:music|gaana)|local\s*(?:music|gaana))\s*(?:bajao|chalao|play)?\s*(.+)?", norm)
    if m_local:
        return player.play_local(m_local.group(1).strip() if m_local.group(1) else "")

    if "youtube" not in norm and "spotify" not in norm:
        m_gaana = re.search(r"(?:gaana\s*bajao|song\s*play\s*karo|play\s*song)\s+(.+)", norm)
        if m_gaana:
            song_name = m_gaana.group(1).strip()
            res = player.play_local(song_name)
            if "couldn't find" in res.lower() or "no audio files" in res.lower():
                return player.play_spotify(song_name)
            return res

    return None
