"""
System Hardware and Power Telemetry Services Facade.

Provides backward-compatible re-exports for audio, display, battery, and workstation power controls.
"""

from __future__ import annotations

from veera.services.system_audio_display import (
    get_volume,
    set_volume,
    volume_up,
    volume_down,
    mute_volume,
    unmute_volume,
    set_brightness,
    brightness_up,
    brightness_down,
    _get_brightness,
)
from veera.services.system_power import (
    get_battery_status,
    take_screenshot,
    get_system_info,
    lock_pc,
    shutdown_pc,
    restart_pc,
    cancel_shutdown,
    sleep_pc,
)

__all__ = [
    "get_volume",
    "set_volume",
    "volume_up",
    "volume_down",
    "mute_volume",
    "unmute_volume",
    "set_brightness",
    "brightness_up",
    "brightness_down",
    "_get_brightness",
    "get_battery_status",
    "take_screenshot",
    "get_system_info",
    "lock_pc",
    "shutdown_pc",
    "restart_pc",
    "cancel_shutdown",
    "sleep_pc",
]
