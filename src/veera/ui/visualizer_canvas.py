"""
Fluid Harmonic Audio Waveform Visualizer Canvas with Dynamic Theme & Wake Aura.
"""

from __future__ import annotations

import math
from typing import Any, List
import customtkinter as ctk

from veera.ui.canvas import (
    ACCENT_AMBER,
    ACCENT_BLUE,
    ACCENT_CYAN,
    ACCENT_GREEN,
    BG_CARD,
)


class AudioWaveVisualizer(ctk.CTkCanvas):
    """Real-time fluid audio waveform and harmonic pulse visualizer canvas."""

    def __init__(self, master: Any, width: int = 400, height: int = 54, **kwargs: Any) -> None:
        super().__init__(
            master, width=width, height=height, bg=BG_CARD, highlightthickness=0, **kwargs
        )
        self.w = width
        self.h = height
        self.mid_y = height // 2
        self.state = "STANDBY"
        self.phase = 0.0
        self._running = True

        self.theme_accent = ACCENT_CYAN
        self.theme_sub = "#082f49"
        self.aura_energy = 0.0

        self.after(35, self._render_loop)

    def set_theme_colors(self, accent: str, sub: str) -> None:
        """Updates active theme colors for baseline wave rendering."""
        self.theme_accent = accent
        self.theme_sub = sub

    def trigger_aura(self) -> None:
        """Injects resonant energy into wave harmonics on wake."""
        self.aura_energy = 1.0

    def set_state(self, state: str) -> None:
        """Transitions wave dynamics to match assistant state."""
        self.state = state

    def _render_loop(self) -> None:
        if not self._running:
            return

        self.delete("all")
        self.phase = (self.phase + 0.12) % (math.pi * 100)
        self.create_line(0, self.mid_y, self.w, self.mid_y, fill="#0c1833", width=1)

        cfg = self._get_wave_config()
        color = cfg["color"]
        sub_color = cfg["sub_color"]
        amp = cfg["amp"] + (self.aura_energy * 14.0)
        freq = cfg["freq"]
        speed = cfg["speed"]

        if self.aura_energy > 0:
            self.aura_energy = max(0.0, self.aura_energy - 0.04)

        # Layer 1: Harmonic ghost sub-wave
        sub_pts: List[float] = []
        step = 6
        for x in range(0, self.w + step, step):
            norm_x = x / self.w
            window = math.sin(norm_x * math.pi) ** 1.5
            y = self.mid_y + math.sin(x * freq * 0.7 - self.phase * speed * 0.8) * (amp * 0.5) * window
            sub_pts.extend([x, y])
        if len(sub_pts) >= 4:
            self.create_line(sub_pts, fill=sub_color, width=1, smooth=True)

        # Layer 2: Primary resonant audio wave
        main_pts: List[float] = []
        for x in range(0, self.w + step, step):
            norm_x = x / self.w
            window = math.sin(norm_x * math.pi) ** 1.8
            y = self.mid_y + math.sin(x * freq + self.phase * speed) * amp * window
            main_pts.extend([x, y])
        if len(main_pts) >= 4:
            self.create_line(main_pts, fill=color, width=2, smooth=True)

        # Layer 3: Central energy node
        if amp > 6.0:
            cx1 = self.w // 2 - 40
            cx2 = self.w // 2 + 40
            y1 = self.mid_y + math.sin(cx1 * freq + self.phase * speed) * amp * 0.9
            y2 = self.mid_y + math.sin(cx2 * freq + self.phase * speed) * amp * 0.9
            self.create_oval(cx1 - 2, y1 - 2, cx1 + 2, y1 + 2, fill="#ffffff", outline=color)
            self.create_oval(cx2 - 2, y2 - 2, cx2 + 2, y2 + 2, fill="#ffffff", outline=color)

        self.after(35, self._render_loop)

    def _get_wave_config(self) -> dict:
        if self.state == "LISTENING":
            return {"color": ACCENT_AMBER, "sub_color": "#78350f", "amp": 18.0, "freq": 0.045, "speed": 1.4}
        if self.state == "PROCESSING":
            return {"color": ACCENT_BLUE, "sub_color": "#1e1b4b", "amp": 11.0, "freq": 0.038, "speed": 1.9}
        if self.state == "SPEAKING":
            return {"color": ACCENT_GREEN, "sub_color": "#064e3b", "amp": 19.0, "freq": 0.052, "speed": 1.5}
        return {"color": self.theme_accent, "sub_color": self.theme_sub, "amp": 4.5, "freq": 0.024, "speed": 0.6}

    def stop(self) -> None:
        self._running = False
