"""
Holographic Arc Reactor Quantum Core with Apple-Style Aura Glow and Dynamic Themes.
"""

from __future__ import annotations

import math
import random
from typing import Any, List
import customtkinter as ctk

BG_DARK: str = "#040711"
BG_CARD: str = "#080f21"
BG_CARD_LIGHT: str = "#0e1a38"
BG_CARD_HOVER: str = "#152852"
BORDER_CYBER: str = "#16274a"
BORDER_GLOW: str = "#00f0ff"

ACCENT_CYAN: str = "#00f0ff"
ACCENT_AMBER: str = "#fbbf24"
ACCENT_BLUE: str = "#6366f1"
ACCENT_GREEN: str = "#10b981"
ACCENT_PURPLE: str = "#a855f7"
ACCENT_RED: str = "#f43f5e"

TEXT_PRIMARY: str = "#f8fafc"
TEXT_MUTED: str = "#64748b"
TEXT_CYAN: str = "#38bdf8"


class ArcReactorCanvas(ctk.CTkCanvas):
    """Animated HUD core with dynamic color themes and Apple-style wake aura burst."""

    def __init__(self, master: Any, width: int = 310, height: int = 270, **kwargs: Any) -> None:
        super().__init__(master, width=width, height=height, bg=BG_CARD, highlightthickness=0, **kwargs)
        self.w, self.h = width, height
        self.cx, self.cy = width // 2, 106

        self.state: str = "STANDBY"
        self.angle: float = 0.0
        self.pulse_phase: float = 0.0
        self.num_bars: int = 26
        self.eq_phases: List[float] = [random.uniform(0, math.pi * 2) for _ in range(self.num_bars)]
        self._running: bool = True

        self.theme_accent = ACCENT_CYAN
        self.theme_glow = "#0c2a52"
        self.theme_sub = "#0284c7"
        self.aura_burst: float = 0.0

        self.after(30, self._animate_loop)

    def set_theme_colors(self, accent: str, glow: str, sub: str) -> None:
        """Dynamically reconfigures canvas palette to match the active theme."""
        self.theme_accent, self.theme_glow, self.theme_sub = accent, glow, sub

    def trigger_aura_glow(self) -> None:
        """Triggers an Apple-like iridescent aura burst when waking up."""
        self.aura_burst = 1.0

    def set_state(self, new_state: str) -> None:
        self.state = new_state

    def _animate_loop(self) -> None:
        if not self._running:
            return

        self.delete("all")
        self.angle = (self.angle + 2.6) % 360
        self.pulse_phase += 0.08

        # Color & Physics selection
        if self.state == "LISTENING":
            core_col, ring_col, glow_col, sub_col = ACCENT_AMBER, "#fde047", "#78350f", "#f59e0b"
            pulse_amp, eq_max_h, eq_speed = 9.0, 32, 0.28
        elif self.state == "PROCESSING":
            core_col, ring_col, glow_col, sub_col = ACCENT_BLUE, "#a5b4fc", "#312e81", self.theme_accent
            pulse_amp, eq_max_h, eq_speed = 6.5, 20, 0.22
        elif self.state == "SPEAKING":
            core_col, ring_col, glow_col, sub_col = ACCENT_GREEN, "#6ee7b7", "#064e3b", "#34d399"
            pulse_amp, eq_max_h, eq_speed = 10.0, 30, 0.25
        else:
            core_col, ring_col, glow_col, sub_col = self.theme_accent, self.theme_accent, self.theme_glow, self.theme_sub
            pulse_amp, eq_max_h, eq_speed = 4.0, 10, 0.08

        r_pulse = math.sin(self.pulse_phase) * pulse_amp

        # Apple-style Aura Wake Halo
        if self.aura_burst > 0.01:
            halo_r = 92 + (1.0 - self.aura_burst) * 28
            halo_w = max(1, int(4 * self.aura_burst))
            self.create_oval(self.cx - halo_r, self.cy - halo_r, self.cx + halo_r, self.cy + halo_r, outline=self.theme_accent, width=halo_w)
            self.create_oval(self.cx - (halo_r - 8), self.cy - (halo_r - 8), self.cx + (halo_r - 8), self.cy + (halo_r - 8), outline="#ffffff", width=1)
            self.aura_burst = max(0.0, self.aura_burst - 0.035)

        # Outer orbital glow rings
        r_out = 84 + r_pulse * 0.4
        self.create_oval(self.cx - r_out, self.cy - r_out, self.cx + r_out, self.cy + r_out, outline=glow_col, width=1)
        self.create_oval(self.cx - (r_out - 6), self.cy - (r_out - 6), self.cx + (r_out - 6), self.cy + (r_out - 6), outline="#112240", width=1)

        # Telemetry markings
        for i in range(36):
            rad = math.radians(i * 10 + self.angle * 0.8)
            card = (i % 9 == 0)
            r1, r2 = 68, (77 if card else 72)
            self.create_line(self.cx + r1 * math.cos(rad), self.cy + r1 * math.sin(rad),
                             self.cx + r2 * math.cos(rad), self.cy + r2 * math.sin(rad),
                             fill=sub_col if card else "#16284a", width=2 if card else 1)

        # Orbit ring & sweeping dual arcs
        r_mid = max(35, 56 + r_pulse * 0.5)
        self.create_oval(self.cx - r_mid, self.cy - r_mid, self.cx + r_mid, self.cy + r_mid, outline=sub_col, width=2)
        arc_ang = (-self.angle * 1.6) % 360
        self.create_arc(self.cx - 46, self.cy - 46, self.cx + 46, self.cy + 46, start=arc_ang, extent=70, outline=core_col, width=3, style="arc")
        self.create_arc(self.cx - 46, self.cy - 46, self.cx + 46, self.cy + 46, start=arc_ang + 180, extent=70, outline=core_col, width=3, style="arc")

        # Hexagon quantum diode & core
        hex_r = max(18, 24 + r_pulse * 0.5)
        pts: List[float] = []
        for k in range(6):
            rk = math.radians(k * 60 + self.angle * 0.4)
            pts.extend([self.cx + hex_r * math.cos(rk), self.cy + hex_r * math.sin(rk)])
        self.create_polygon(pts, outline=core_col, fill="#071b38", width=2)
        r_dot = max(5, 7 + r_pulse * 0.2)
        self.create_oval(self.cx - r_dot, self.cy - r_dot, self.cx + r_dot, self.cy + r_dot, fill="#ffffff", outline=core_col, width=2)

        # Multi-band frequency equalizer
        baseline, bar_w, sp = 248, 6, 4
        tot_w = self.num_bars * (bar_w + sp) - sp
        start_x = (self.w - tot_w) // 2
        self.create_rectangle(start_x - 10, baseline - eq_max_h - 8, start_x + tot_w + 10, baseline + 6, fill="#050a18", outline="#132347", width=1)

        for i in range(self.num_bars):
            self.eq_phases[i] += eq_speed
            w = (math.sin(self.eq_phases[i] + i * 0.38) * 0.6 + math.cos(self.eq_phases[i] * 1.2 - i * 0.25) * 0.4 + 1.0) / 2.0
            hb = max(3, w * eq_max_h)
            bx = start_x + i * (bar_w + sp)
            col = "#ffffff" if w > 0.75 else (core_col if w > 0.35 else ring_col)
            self.create_rectangle(bx, baseline - hb, bx + bar_w, baseline, fill=col, outline="")
            self.create_rectangle(bx, baseline + 1, bx + bar_w, baseline + 1 + max(1, hb * 0.28), fill="#0c234a", outline="")

        self.after(30, self._animate_loop)

    def stop(self) -> None:
        self._running = False
