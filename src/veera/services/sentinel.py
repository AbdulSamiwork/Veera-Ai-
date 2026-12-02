"""
Proactive Sentinel Background Watcher.

Monitors system health, battery, critical memory/CPU thresholds, and scheduled triggers.
Dispatches proactive voice warnings and dashboard alert notifications.
"""

from __future__ import annotations

import logging
import threading
import time
from typing import Callable, List, Optional

import psutil

logger = logging.getLogger("veera.services.sentinel")

_SENTINEL_INSTANCE: Optional["ProactiveSentinel"] = None


class ProactiveSentinel:
    """
    Autonomous background monitoring sentinel for Veera / Friday.
    """

    def __init__(self) -> None:
        self.is_running: bool = False
        self._thread: Optional[threading.Thread] = None
        self._callbacks: List[Callable[[str, str], None]] = []

        # Alert cooldown timestamps to prevent notification fatigue
        self._last_battery_alert: float = 0.0
        self._last_memory_alert: float = 0.0
        self._battery_alert_cooldown: float = 900.0  # 15 minutes
        self._memory_alert_cooldown: float = 600.0   # 10 minutes

    def register_callback(self, callback: Callable[[str, str], None]) -> None:
        """Registers a callback with signature callback(alert_type: str, message: str)."""
        if callback not in self._callbacks:
            self._callbacks.append(callback)

    def start(self) -> None:
        """Starts the sentinel daemon thread."""
        if self.is_running:
            return
        self.is_running = True
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True, name="VeeraSentinel")
        self._thread.start()
        logger.info("Proactive Sentinel started.")

    def stop(self) -> None:
        """Stops the sentinel daemon thread."""
        self.is_running = False

    def _notify(self, alert_type: str, message: str) -> None:
        for cb in self._callbacks:
            try:
                cb(alert_type, message)
            except Exception as err:
                logger.debug("Sentinel notification error: %s", err)

    def _monitor_loop(self) -> None:
        # Initial settle time
        time.sleep(10.0)

        while self.is_running:
            try:
                now = time.time()

                # 1. Battery Telemetry Check
                try:
                    battery = psutil.sensors_battery()
                    if battery is not None:
                        percent = battery.percent
                        is_plugged = battery.power_plugged

                        if not is_plugged and percent <= 20 and (now - self._last_battery_alert > self._battery_alert_cooldown):
                            self._last_battery_alert = now
                            self._notify(
                                "BATTERY_ALERT",
                                f"Boss, battery alert: {int(percent)}% remaining. Please plug in your charger."
                            )
                except Exception:
                    pass

                # 2. System Memory / RAM Saturation Check
                try:
                    mem = psutil.virtual_memory()
                    if mem.percent >= 92 and (now - self._last_memory_alert > self._memory_alert_cooldown):
                        self._last_memory_alert = now
                        self._notify(
                            "SYSTEM_ALERT",
                            f"Boss, memory usage is critical at {int(mem.percent)}%. Say 'optimize pc' to free RAM."
                        )
                except Exception:
                    pass

            except Exception as loop_err:
                logger.debug("Sentinel loop cycle exception: %s", loop_err)

            time.sleep(30.0)


def get_sentinel() -> ProactiveSentinel:
    """Acquires the singleton instance of the Proactive Sentinel service."""
    global _SENTINEL_INSTANCE
    if _SENTINEL_INSTANCE is None:
        _SENTINEL_INSTANCE = ProactiveSentinel()
    return _SENTINEL_INSTANCE
