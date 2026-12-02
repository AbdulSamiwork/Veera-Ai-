"""
Siri-Style Floating Iridescent Glowing Orb Overlay.

Provides a compact borderless desktop overlay that pops up when activated from background,
rendering an animated Siri iridescent glowing orb, real-time status, and quick HUD expansion.
"""

from __future__ import annotations

import math
from typing import Any, Callable, Optional
import customtkinter as ctk

BG_OVERLAY = "#060d1e"
BORDER_CYAN = "#00f0ff"
BORDER_GLOW = "#38bdf8"
TEXT_MUTED = "#94a3b8"


class SiriOrbCanvas(ctk.CTkCanvas):
    """Real-time multi-layer iridescent animated Siri glowing orb canvas."""

    def __init__(self, master: Any, size: int = 68, **kwargs: Any) -> None:
        super().__init__(master, width=size, height=size, bg=BG_OVERLAY, highlightthickness=0, **kwargs)
        self.sz = size
        self.cx = size // 2
        self.cy = size // 2
        self.phase = 0.0
        self.pulse = 0.0
        self.is_active = True
        self._running = True
        self.after(30, self._animate_loop)

    def _animate_loop(self) -> None:
        if not self._running:
            return
        self.delete("all")
        self.phase = (self.phase + 0.12) % (math.pi * 2)
        p = math.sin(self.phase) * 3.5

        # Ambient iridescent halo aura
        r_halo = max(10, 26 + p)
        self.create_oval(self.cx - r_halo, self.cy - r_halo, self.cx + r_halo, self.cy + r_halo, outline="#082f49", width=3)
        self.create_oval(self.cx - r_halo + 3, self.cy - r_halo + 3, self.cx + r_halo - 3, self.cy + r_halo - 3, outline="#1e1b4b", width=2)

        # Orbiting iridescent glowing nodes (Cyan, Purple, Magenta, Azure)
        palette = ["#00f0ff", "#a855f7", "#f43f5e", "#38bdf8"]
        node_r = 14 + p * 0.5
        for i, col in enumerate(palette):
            ang = self.phase + i * (math.pi / 2)
            nx = self.cx + math.cos(ang) * (6 + p * 0.4)
            ny = self.cy + math.sin(ang) * (6 + p * 0.4)
            self.create_oval(nx - node_r, ny - node_r, nx + node_r, ny + node_r, outline=col, width=2)

        # Central radiant energy core
        r_core = max(4, 7 + p * 0.6)
        self.create_oval(self.cx - r_core, self.cy - r_core, self.cx + r_core, self.cy + r_core, fill="#ffffff", outline="#00f0ff", width=2)

        self.after(30, self._animate_loop)

    def stop(self) -> None:
        self._running = False


class SiriGlowOverlay(ctk.CTkToplevel):
    """Floating borderless desktop widget appearing on wake word activation."""

    def __init__(
        self,
        master: Any,
        on_expand_full: Optional[Callable[[], None]] = None,
        on_dismiss: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(master)
        self.on_expand_full = on_expand_full
        self.on_dismiss = on_dismiss
        self.withdraw()
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        self.configure(fg_color=BG_OVERLAY)

        self.w, self.h = 360, 84
        self._dismiss_job: Optional[str] = None

        card = ctk.CTkFrame(
            self, width=self.w, height=self.h, fg_color=BG_OVERLAY,
            corner_radius=24, border_width=2, border_color=BORDER_CYAN
        )
        card.pack(fill="both", expand=True)
        card.pack_propagate(False)

        # Left: Siri Orb Animated Icon
        self.orb = SiriOrbCanvas(card, size=68)
        self.orb.pack(side="left", padx=(10, 4), pady=8)

        # Center: Telemetry and Transcript Info
        info_box = ctk.CTkFrame(card, fg_color="transparent")
        info_box.pack(side="left", fill="both", expand=True, pady=10)

        top_line = ctk.CTkFrame(info_box, fg_color="transparent")
        top_line.pack(fill="x")

        lbl_title = ctk.CTkLabel(
            top_line, text="VEERA // SIRI AURA",
            font=ctk.CTkFont(family="Consolas", size=10, weight="bold"),
            text_color=BORDER_GLOW,
        )
        lbl_title.pack(side="left")

        self.lbl_status = ctk.CTkLabel(
            top_line, text="● AWAKE",
            font=ctk.CTkFont(family="Segoe UI", size=9, weight="bold"),
            text_color="#00f0ff", fg_color="#091c36", corner_radius=8, padx=6, pady=1,
        )
        self.lbl_status.pack(side="left", padx=8)

        self.lbl_text = ctk.CTkLabel(
            info_box, text="Listening for command...",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color="#ffffff", anchor="w",
        )
        self.lbl_text.pack(fill="x", pady=(3, 0))

        # Right: Quick Controls
        btn_box = ctk.CTkFrame(card, fg_color="transparent")
        btn_box.pack(side="right", padx=(4, 12), pady=10)

        self.btn_expand = ctk.CTkButton(
            btn_box, text="🗖 HUD", width=44, height=26, corner_radius=8,
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            fg_color="#0e1a38", hover_color="#1e293b", text_color="#38bdf8",
            border_width=1, border_color="#16274a", command=self._handle_expand,
        )
        self.btn_expand.pack(pady=(0, 4))

        self.btn_close = ctk.CTkButton(
            btn_box, text="✕", width=44, height=22, corner_radius=8,
            font=ctk.CTkFont(family="Segoe UI", size=9, weight="bold"),
            fg_color="#180e14", hover_color="#330e1e", text_color="#fda4af",
            border_width=1, border_color="#471329", command=self._handle_dismiss,
        )
        self.btn_close.pack()

    def _handle_expand(self) -> None:
        self.withdraw()
        if self.on_expand_full: self.on_expand_full()

    def _handle_dismiss(self) -> None:
        self.withdraw()
        if self.on_dismiss: self.on_dismiss()

    def show_awake(self, state: str = "LISTENING", text: str = "Listening for command...") -> None:
        """Positions and elevates the glowing overlay on the screen."""
        if self._dismiss_job:
            self.after_cancel(self._dismiss_job)
            self._dismiss_job = None

        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x, y = sw - self.w - 24, sh - self.h - 60
        self.geometry(f"{self.w}x{self.h}+{x}+{y}")

        self.deiconify()
        self.lift()
        self.attributes("-topmost", True)
        self.update_status(state, text)

    def update_status(self, state: str, text: str) -> None:
        """Refreshes status pill, live prompt text, and auto-dismiss timer."""
        cols = {
            "STANDBY": ("● STANDBY", "#64748b", "#0f172a"),
            "LISTENING": ("🎙️ LISTENING", "#00f0ff", "#082f49"),
            "PROCESSING": ("🧠 THINKING", "#a855f7", "#1e1b4b"),
            "SPEAKING": ("🔊 TRANSMITTING", "#4ade80", "#022c22"),
        }
        lbl, fg, bg = cols.get(state, (f"● {state}", "#38bdf8", "#091c36"))
        self.lbl_status.configure(text=lbl, text_color=fg, fg_color=bg)
        if text:
            display_t = text if len(text) <= 38 else f"{text[:35]}..."
            self.lbl_text.configure(text=display_t)

        if state == "STANDBY":
            if self._dismiss_job: self.after_cancel(self._dismiss_job)
            self._dismiss_job = self.after(4200, self.withdraw)
