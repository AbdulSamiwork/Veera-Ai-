"""
System and Audio Hardware Command Router.

Routes master volume, screen brightness, battery, workstation power, and TTS voice settings.
"""

from __future__ import annotations

import re

from veera.core.commands.parser import _normalise
from veera.services.system_controls import (
    volume_up, volume_down, set_volume, mute_volume, unmute_volume, get_volume,
    brightness_up, brightness_down, set_brightness,
    get_battery_status, take_screenshot, get_system_info,
    lock_pc, shutdown_pc, restart_pc, cancel_shutdown, sleep_pc,
)
from veera.core.audio_engine import (
    set_voice, set_speech_rate, set_tts_engine,
    list_available_voices, get_voice_status,
)


def _handle_system_command(text: str) -> str | None:
    """Match system and hardware control intents."""
    norm = _normalise(text)

    # Volume Controls
    vol_set = re.search(r"(?:volume|awaz|sound|vol)\s*(?:set|ko|pe|par|rakh|karo)?\s*(\d{1,3})", norm)
    if vol_set:
        return set_volume(int(vol_set.group(1)))

    if re.search(r"(?:volume|awaz|sound|vol)\s*(?:up|increase|barha|ziyada|upar|badha|loud)", norm) \
       or re.search(r"(?:increase|raise|barha|upar|loud)\s*(?:the\s*)?(?:volume|awaz|sound)", norm):
        return volume_up()

    if re.search(r"(?:volume|awaz|sound|vol)\s*(?:down|decrease|kam|neeche|low|reduce|quiet)", norm) \
       or re.search(r"(?:decrease|lower|reduce|kam|neeche|quiet)\s*(?:the\s*)?(?:volume|awaz|sound)", norm):
        return volume_down()

    if re.search(r"\b(?:mute|chup|silent mode|awaz band)\b", norm):
        return mute_volume()

    if re.search(r"\b(?:unmute|awaz chalu|unmute karo|sound on)\b", norm):
        return unmute_volume()

    if re.search(r"(?:what|kitni|kya|current|check)\s*(?:is)?\s*(?:the)?\s*(?:volume|awaz)", norm) \
       or norm in ("volume", "awaz", "sound level"):
        level = get_volume()
        return f"Current volume is {level} percent, Boss." if level >= 0 else "Sorry Boss, I couldn't read the volume."

    # Brightness Controls
    bright_set = re.search(r"(?:brightness|roshni|screen)\s*(?:set|ko|pe|par|rakh|karo)?\s*(\d{1,3})", norm)
    if bright_set:
        return set_brightness(int(bright_set.group(1)))

    if re.search(r"(?:brightness|roshni|screen)\s*(?:up|increase|barha|ziyada|upar)", norm) \
       or re.search(r"(?:increase|barha)\s*(?:the\s*)?(?:brightness|roshni)", norm):
        return brightness_up()

    if re.search(r"(?:brightness|roshni|screen)\s*(?:down|decrease|kam|neeche|reduce)", norm) \
       or re.search(r"(?:decrease|kam|reduce)\s*(?:the\s*)?(?:brightness|roshni)", norm):
        return brightness_down()

    # Hardware Telemetry
    if re.search(r"\b(?:battery|charge|charging|kitni battery|battery status|power status)\b", norm):
        return get_battery_status()

    if re.search(r"\b(?:screenshot|screen shot|screen capture|snap|ss le|capture screen|screen grab)\b", norm):
        return take_screenshot()

    if re.search(r"\b(?:system info|system status|cpu|ram|disk|hardware status|pc status|computer status)\b", norm):
        return get_system_info()

    # Power Controls
    if re.search(r"\b(?:cancel shutdown|shutdown cancel|abort shutdown|stop shutdown|band mat karo pc)\b", norm):
        return cancel_shutdown()

    if re.search(r"\b(?:confirm shutdown pc|confirm shutdown|pakka pc band karo|yes shutdown pc|force shutdown pc)\b", norm):
        return shutdown_pc()

    if (re.search(r"\b(?:shutdown the pc|shutdown my pc|shutdown the computer|shutdown my computer|pc ko shutdown karo|computer ko shutdown karo)\b", norm)
        or norm in ("shutdown pc", "shutdown computer", "turn off pc", "turn off computer", "pc band karo", "computer band karo", "pc shutdown")):
        return "Boss, to protect your open work, please say 'confirm shutdown pc' if you really want to turn off the computer."

    if (re.search(r"\b(?:restart the pc|restart my pc|restart the computer|restart my computer|pc ko restart karo)\b", norm)
        or norm in ("restart pc", "restart computer", "reboot pc", "reboot computer")):
        if "friday" not in norm:
            return restart_pc()

    if (re.search(r"\b(?:put pc to sleep|sleep my pc|sleep the pc|computer ko sulao|pc ko sleep karo)\b", norm)
        or norm in ("sleep pc", "sleep computer")):
        return sleep_pc()

    if (re.search(r"\b(?:lock the pc|lock my pc|lock the screen|lock screen|pc ko lock karo)\b", norm)
        or norm in ("lock pc", "lock computer", "lock screen")):
        return lock_pc()

    return None


def _handle_voice_command(text: str) -> str | None:
    """Match voice personality, TTS engine, speech speed, and language commands."""
    norm = text.lower().strip()

    m_voice = re.search(r"(?:change\s+voice\s+(?:to\s+)?|awaaz\s+badl(?:o|na)?\s+(?:to\s+)?|voice\s+(?:badl(?:o|na)?|switch)\s+(?:to\s+)?|switch\s+voice\s+to\s+)(\w+)", norm)
    if m_voice:
        return set_voice(m_voice.group(1).strip())

    if re.search(r"\b(?:urdu\s*(?:mein\s*bolo|voice|awaaz)|pakistani\s*voice)\b", norm):
        return set_voice("uzma")
    if re.search(r"\b(?:british\s*voice|friday\s*voice|english\s*voice)\b", norm):
        return set_voice("sonia")
    if re.search(r"\b(?:male\s*voice|larke\s*ki\s*awaaz|mardon\s*wali\s*awaaz)\b", norm):
        return set_voice("guy")
    if re.search(r"\b(?:female\s*voice|larki\s*ki\s*awaaz|aurat\s*ki\s*awaaz)\b", norm):
        return set_voice("aria")

    if re.search(r"\b(?:tez\s*bol(?:o)?|speed\s*(?:tez|badhao)|speak\s*faster|speed\s*up|fast\s*speed)\b", norm):
        return set_speech_rate("fast")
    if re.search(r"\b(?:dhire\s*bol(?:o)?|aahista\s*bol(?:o)?|speed\s*kam|speak\s*slower|slow\s*down)\b", norm):
        return set_speech_rate("slow")
    if re.search(r"\b(?:normal\s*speed|normal\s*bol(?:o)?|default\s*speed|reset\s*speed)\b", norm):
        return set_speech_rate("normal")

    if re.search(r"\b(?:neural\s*voice(?:\s*on)?|edge\s*tts(?:\s*on)?|ai\s*voice(?:\s*on)?)\b", norm):
        return set_tts_engine("neural")
    if re.search(r"\b(?:local\s*voice(?:\s*on)?|offline\s*voice(?:\s*on)?|windows\s*voice)\b", norm):
        return set_tts_engine("local")

    if re.search(r"\b(?:list\s*voices?|available\s*voices?|konsi\s*awaaz(?:ein)?|show\s*voices?|voices?\s*list)\b", norm):
        return list_available_voices()
    if re.search(r"\b(?:voice\s*status|voice\s*settings|awaaz\s*ki\s*settings)\b", norm):
        return get_voice_status()

    return None
