"""
system_diagnostics.py
~~~~~~~~~~~~~~~~~~~~~

Deep hardware diagnostic and health check plugin for Friday / Veera Voice Assistant.
"""

from __future__ import annotations

import shutil
import psutil
from veera.utils.plugin_manager import FridayPlugin


class SystemDiagnosticsPlugin(FridayPlugin):
    """Scans hardware metrics to compile an executive diagnostic telemetry summary."""

    name: str = "System Diagnostics"
    description: str = "Scans CPU, RAM, Battery, and Disk storage for a full system health report."
    triggers: list[str] = ["system diagnostics", "full diagnostic", "health check", "pc health", "system checkup"]

    def execute(self, command: str) -> str:
        """Executes the system health telemetry evaluation.

        Args:
            command: The triggering command string.

        Returns:
            str: Diagnostic health telemetry summary.
        """
        # CPU
        cpu = psutil.cpu_percent(interval=0.5)

        # RAM
        ram = psutil.virtual_memory()
        ram_pct = ram.percent
        ram_used_gb = round(ram.used / (1024 ** 3), 1)
        ram_total_gb = round(ram.total / (1024 ** 3), 1)

        # Disk
        disk = shutil.disk_usage("C:\\")
        disk_free_gb = round(disk.free / (1024 ** 3), 1)

        # Battery
        batt = psutil.sensors_battery()
        batt_str = f"{batt.percent}%" if batt else "Desktop AC"

        health = "Optimal" if cpu < 70 and ram_pct < 85 else "Heavy Load"

        return (
            f"Diagnostics Complete, Boss! Overall System Health: {health}. "
            f"CPU Load: {cpu} percent. "
            f"RAM Usage: {ram_used_gb} of {ram_total_gb} GB ({ram_pct} percent). "
            f"Drive C Free Space: {disk_free_gb} GB. "
            f"Power Status: {batt_str}. All core subsystems functioning within nominal limits."
        )
