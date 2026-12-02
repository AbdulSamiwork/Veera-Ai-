"""
System Audio Endpoint and Display Brightness Controls.
"""

from __future__ import annotations

import logging
import subprocess
import warnings
from typing import Optional

warnings.filterwarnings("ignore", category=UserWarning, module="pycaw")

logger = logging.getLogger("veera.services.system.audio_display")

_CACHED_VOLUME_INTERFACE = None


def _get_volume_interface():
    """Acquires and caches the Windows Core Audio IAudioEndpointVolume COM interface."""
    global _CACHED_VOLUME_INTERFACE
    if _CACHED_VOLUME_INTERFACE is not None:
        return _CACHED_VOLUME_INTERFACE

    try:
        import comtypes
        try:
            comtypes.CoInitialize()
        except OSError:
            pass
        from ctypes import cast, POINTER
        from comtypes import CLSCTX_ALL
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

        speakers = AudioUtilities.GetSpeakers()
        raw_device = getattr(speakers, "_dev", speakers)
        if not hasattr(raw_device, "Activate"):
            raw_device = getattr(speakers, "ActivateObject", None)
            if raw_device is None:
                return None

        interface = raw_device.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        _CACHED_VOLUME_INTERFACE = cast(interface, POINTER(IAudioEndpointVolume))
        return _CACHED_VOLUME_INTERFACE
    except Exception as err:
        logger.debug("Failed to bind Core Audio COM endpoint: %s", err)
        return None


def get_volume() -> int:
    """Retrieves current master volume level (0-100)."""
    global _CACHED_VOLUME_INTERFACE
    vol_interface = _get_volume_interface()
    if vol_interface:
        try:
            return int(round(vol_interface.GetMasterVolumeLevelScalar() * 100))
        except Exception:
            _CACHED_VOLUME_INTERFACE = None
    return -1


def set_volume(level: int) -> str:
    """Sets master volume level."""
    global _CACHED_VOLUME_INTERFACE
    clamped = max(0, min(100, level))
    vol_interface = _get_volume_interface()
    if vol_interface:
        try:
            vol_interface.SetMasterVolumeLevelScalar(clamped / 100.0, None)
            return f"Volume set to {clamped} percent, Boss."
        except Exception:
            _CACHED_VOLUME_INTERFACE = None

    try:
        subprocess.run(
            ["powershell", "-Command",
             "$obj = New-Object -ComObject WScript.Shell; "
             + "; ".join(["$obj.SendKeys([char]174)"] * 25) + "; "
             + "; ".join(["$obj.SendKeys([char]175)"] * (clamped // 2))],
            capture_output=True, timeout=5
        )
        return f"Volume set to approximately {clamped} percent, Boss."
    except Exception as err:
        logger.error("PowerShell volume fallback failed: %s", err)
        return "Sorry Boss, I couldn't control the volume."


def volume_up(step: int = 10) -> str:
    """Increases master volume."""
    current = get_volume()
    if current >= 0:
        return set_volume(min(100, current + step))
    try:
        subprocess.run(
            ["powershell", "-Command",
             f"$obj = New-Object -ComObject WScript.Shell; " + "; ".join(["$obj.SendKeys([char]175)"] * (step // 2))],
            capture_output=True, timeout=5
        )
        return "Volume increased, Boss."
    except Exception:
        return "Sorry Boss, I couldn't increase the volume."


def volume_down(step: int = 10) -> str:
    """Decreases master volume."""
    current = get_volume()
    if current >= 0:
        return set_volume(max(0, current - step))
    try:
        subprocess.run(
            ["powershell", "-Command",
             f"$obj = New-Object -ComObject WScript.Shell; " + "; ".join(["$obj.SendKeys([char]174)"] * (step // 2))],
            capture_output=True, timeout=5
        )
        return "Volume decreased, Boss."
    except Exception:
        return "Sorry Boss, I couldn't decrease the volume."


def mute_volume() -> str:
    """Mutes the master audio output."""
    vol_interface = _get_volume_interface()
    if vol_interface:
        try:
            vol_interface.SetMute(1, None)
            return "Volume muted, Boss."
        except Exception:
            pass
    return "Sorry Boss, I couldn't mute the volume."


def unmute_volume() -> str:
    """Unmutes the master audio output."""
    vol_interface = _get_volume_interface()
    if vol_interface:
        try:
            vol_interface.SetMute(0, None)
            return "Volume unmuted, Boss."
        except Exception:
            pass
    return "Sorry Boss, I couldn't unmute the volume."


def _get_brightness() -> int:
    """Queries display brightness level via SBC library with WMI fallback."""
    try:
        import screen_brightness_control as sbc
        return sbc.get_brightness(display=0)[0]
    except Exception:
        try:
            res = subprocess.run(
                ["powershell", "-Command", "(Get-CimInstance -Namespace root/WMI -Class WmiMonitorBrightness).CurrentBrightness"],
                capture_output=True, text=True, timeout=5
            )
            return int(res.stdout.strip())
        except Exception:
            return -1


def set_brightness(level: int) -> str:
    """Sets the display brightness level."""
    clamped = max(0, min(100, level))
    try:
        import screen_brightness_control as sbc
        sbc.set_brightness(clamped, display=0)
        return f"Brightness set to {clamped} percent, Boss."
    except Exception:
        try:
            subprocess.run(
                ["powershell", "-Command",
                 f"(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, {clamped})"],
                capture_output=True, timeout=5
            )
            return f"Brightness set to {clamped} percent, Boss."
        except Exception as err:
            logger.error("Failed setting display brightness: %s", err)
            return "Sorry Boss, I couldn't adjust the display brightness."


def brightness_up(step: int = 15) -> str:
    """Increases display brightness."""
    curr = _get_brightness()
    target = min(100, (curr + step) if curr >= 0 else 75)
    return set_brightness(target)


def brightness_down(step: int = 15) -> str:
    """Decreases display brightness."""
    curr = _get_brightness()
    target = max(10, (curr - step) if curr >= 0 else 40)
    return set_brightness(target)
