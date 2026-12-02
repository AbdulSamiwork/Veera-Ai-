"""
Hardware Telemetry and Clock Footer Component.

Renders live system hardware vitals (CPU, RAM, Battery, Volume) and timestamp dock.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any
import customtkinter as ctk
import psutil

from veera.ui.canvas import BG_CARD, BORDER_CYBER, TEXT_CYAN, ACCENT_CYAN
from veera.services.system_controls import get_volume


class FooterComponent(ctk.CTkFrame):
    """Bottom telemetry dock component for the Friday Dashboard."""

    def __init__(self, parent: Any) -> None:
        super().__init__(parent, fg_color="transparent", corner_radius=0)

        divider = ctk.CTkFrame(self, fg_color=BORDER_CYBER, height=1, corner_radius=0)
        divider.pack(fill="x")

        footer = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0, height=44)
        footer.pack(fill="x")
        footer.pack_propagate(False)

        bar_inner = ctk.CTkFrame(footer, fg_color="transparent")
        bar_inner.pack(fill="both", expand=True, padx=18, pady=6)

        def make_metric_pill(default_text: str) -> ctk.CTkLabel:
            f = ctk.CTkFrame(bar_inner, fg_color="#09142b", corner_radius=10, border_width=1, border_color="#14264b")
            f.pack(side="left", padx=(0, 10))
            lbl = ctk.CTkLabel(
                f, text=default_text,
                font=ctk.CTkFont(family="Consolas", size=11, weight="bold"),
                text_color=TEXT_CYAN, padx=12, pady=2,
            )
            lbl.pack()
            return lbl

        self.lbl_cpu = make_metric_pill("⚡ CPU: --%")
        self.lbl_ram = make_metric_pill("🧠 RAM: --%")
        self.lbl_battery = make_metric_pill("🔋 BATTERY: --")
        self.lbl_vol = make_metric_pill("🔊 VOL: --%")

        clock_pill = ctk.CTkFrame(bar_inner, fg_color="#09142b", corner_radius=10, border_width=1, border_color="#14264b")
        clock_pill.pack(side="right")
        self.lbl_clock = ctk.CTkLabel(
            clock_pill, text="",
            font=ctk.CTkFont(family="Consolas", size=11, weight="bold"),
            text_color=ACCENT_CYAN, padx=14, pady=2,
        )
        self.lbl_clock.pack()

    def update_metrics(self) -> None:
        """Polls current host hardware metrics and updates labels."""
        try:
            cpu_pct = psutil.cpu_percent(interval=None)
            ram = psutil.virtual_memory()

            cpu_col = "#10b981" if cpu_pct < 60 else ("#fbbf24" if cpu_pct < 85 else "#f43f5e")
            self.lbl_cpu.configure(text=f"⚡ CPU: {cpu_pct:.0f}%", text_color=cpu_col)

            ram_col = "#10b981" if ram.percent < 70 else ("#fbbf24" if ram.percent < 88 else "#f43f5e")
            self.lbl_ram.configure(text=f"🧠 RAM: {ram.percent:.0f}%", text_color=ram_col)

            batt = psutil.sensors_battery()
            if batt:
                plugged = "⚡" if batt.power_plugged else "🔋"
                self.lbl_battery.configure(text=f"{plugged} BAT: {batt.percent:.0f}%")
            else:
                self.lbl_battery.configure(text="⚡ BAT: AC POWER")

            vol = get_volume()
            if vol >= 0:
                self.lbl_vol.configure(text=f"🔊 VOL: {vol}%")

            self.lbl_clock.configure(text=datetime.now().strftime("%Y-%m-%d  %H:%M:%S"))
        except Exception:
            pass
