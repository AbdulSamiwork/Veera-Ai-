"""
System Power, Battery Telemetry, and Workstation State Services.
"""

from __future__ import annotations

import ctypes
import datetime
import logging
import os
import subprocess
import sys

import psutil

logger = logging.getLogger("veera.services.system.power")


def get_battery_status() -> str:
    """Retrieves battery charge and AC status."""
    try:
        battery = psutil.sensors_battery()
        if battery is None:
            return "This system is running on continuous desktop AC power, Boss."
        pct = int(round(battery.percent))
        plugged = battery.power_plugged
        if plugged:
            return f"Battery is at {pct} percent and actively charging, Boss."
        secs = battery.secsleft
        if secs != psutil.BATTERY_TIME_UNLIMITED and secs != psutil.BATTERY_TIME_UNKNOWN and secs > 0:
            hrs, mins = secs // 3600, (secs % 3600) // 60
            return f"Battery is at {pct} percent. Estimated runtime is {hrs} hours and {mins} minutes, Boss."
        return f"Battery is at {pct} percent and discharging, Boss."
    except Exception as err:
        logger.error("Battery check failed: %s", err)
        return "Sorry Boss, I couldn't read the battery status."


def take_screenshot(filename: str | None = None) -> str:
    """Captures and stores primary desktop screenshot."""
    try:
        from PIL import ImageGrab
        pic_dir = os.path.join(os.path.expanduser("~"), "Pictures", "Screenshots")
        os.makedirs(pic_dir, exist_ok=True)
        name = filename or f"screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        path = os.path.join(pic_dir, name)
        ImageGrab.grab().save(path)
        return f"Screenshot captured and stored in your Screenshots folder, Boss."
    except Exception as err:
        logger.error("Screenshot capture failed: %s", err)
        return "Sorry Boss, I couldn't take a screenshot."


def get_system_info() -> str:
    """Audits CPU, RAM, and drive utilization telemetry."""
    try:
        cpu = psutil.cpu_percent(interval=0.5)
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage("C:\\")
        return (
            f"Boss, here is the hardware status. CPU utilization is {cpu} percent. "
            f"RAM is {ram.percent} percent allocated, {ram.available // (1024**3)} gigabytes free. "
            f"Primary storage drive C has {disk.free // (1024**3)} gigabytes available."
        )
    except Exception as err:
        logger.error("Hardware audit failed: %s", err)
        return "Sorry Boss, I couldn't read the hardware telemetry."


def lock_pc() -> str:
    """Locks the active workstation console."""
    try:
        ctypes.windll.user32.LockWorkStation()
        return "Workstation locked, Boss."
    except Exception as err:
        logger.error("Failed locking session: %s", err)
        return "Sorry Boss, I couldn't lock the workstation."


def shutdown_pc(delay: int = 10) -> str:
    """Initiates staged workstation shutdown."""
    try:
        subprocess.run(["shutdown", "/s", "/t", str(delay)], check=True)
        return f"Workstation shutdown initiated. System will power down in {delay} seconds, Boss."
    except Exception as err:
        logger.error("Shutdown initiation failed: %s", err)
        return "Sorry Boss, I couldn't initiate the shutdown sequence."


def restart_pc(delay: int = 10) -> str:
    """Initiates staged workstation reboot."""
    try:
        subprocess.run(["shutdown", "/r", "/t", str(delay)], check=True)
        return f"Workstation reboot sequence initiated in {delay} seconds, Boss."
    except Exception as err:
        logger.error("Reboot initiation failed: %s", err)
        return "Sorry Boss, I couldn't initiate the reboot sequence."


def cancel_shutdown() -> str:
    """Aborts any scheduled shutdown or reboot procedure."""
    try:
        subprocess.run(["shutdown", "/a"], check=True)
        return "Scheduled shutdown sequence aborted, Boss."
    except Exception as err:
        logger.debug("Cancel shutdown error: %s", err)
        return "No scheduled shutdown sequence was active to cancel, Boss."


def sleep_pc() -> str:
    """Suspends the workstation to ACPI sleep mode."""
    try:
        subprocess.run(["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"], check=True)
        return "Putting the computer to sleep, Boss."
    except Exception as err:
        logger.error("Sleep request failed: %s", err)
        return "Sorry Boss, I couldn't put the system to sleep."
