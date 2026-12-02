"""
Quantum Core and Action Protocols Panel Component.

Renders Arc Reactor animation, wake-up button, and shortcut protocol dispatchers.
"""

from __future__ import annotations

from typing import Any, Callable, Optional
import customtkinter as ctk

from veera.ui.canvas import (
    ArcReactorCanvas, BG_CARD, BG_CARD_LIGHT, BG_CARD_HOVER,
    BORDER_CYBER, BORDER_GLOW, TEXT_CYAN, TEXT_MUTED, TEXT_PRIMARY,
)


class CorePanelComponent(ctk.CTkFrame):
    """Left column containing the holographic core and protocol shortcuts."""

    def __init__(
        self,
        parent: Any,
        on_wake_click: Optional[Callable[[], None]] = None,
        on_protocol_cmd: Optional[Callable[[str], None]] = None,
    ) -> None:
        super().__init__(
            parent, fg_color=BG_CARD, corner_radius=18,
            border_width=1, border_color=BORDER_CYBER, width=340
        )
        self.pack_propagate(False)
        self.on_wake_click = on_wake_click
        self.on_protocol_cmd = on_protocol_cmd

        lbl_core = ctk.CTkLabel(
            self, text="QUANTUM CORE & SPECTRUM",
            font=ctk.CTkFont(family="Consolas", size=10, weight="bold"),
            text_color=TEXT_CYAN,
        )
        lbl_core.pack(pady=(12, 0))

        self.canvas_core = ArcReactorCanvas(self, width=310, height=265)
        self.canvas_core.pack(pady=2)

        state_pill = ctk.CTkFrame(self, fg_color="#09142b", corner_radius=12, border_width=1, border_color="#14264b")
        state_pill.pack(fill="x", padx=16, pady=(0, 8))

        self.lbl_core_state = ctk.CTkLabel(
            state_pill, text="Say 'Friday' or 'Veera' to activate",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color=TEXT_MUTED, pady=4,
        )
        self.lbl_core_state.pack()

        self.btn_listen = ctk.CTkButton(
            self, text="🎙️ Wake Up",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color="#0369a1", hover_color="#0284c7", text_color="#ffffff",
            height=40, corner_radius=12, border_width=1, border_color=BORDER_GLOW,
            command=self._on_wake_pressed,
        )
        self.btn_listen.pack(fill="x", padx=16, pady=(0, 10))

        self._build_protocols_scroll()

    def _on_wake_pressed(self) -> None:
        if self.on_wake_click:
            self.on_wake_click()

    def _build_protocols_scroll(self) -> None:
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent", corner_radius=12)
        scroll.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        scroll.columnconfigure((0, 1), weight=1)

        def add_btn(text: str, cmd: str, r: int, c: int) -> None:
            btn = ctk.CTkButton(
                scroll, text=text,
                font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                fg_color=BG_CARD_LIGHT, hover_color=BG_CARD_HOVER,
                border_width=1, border_color=BORDER_CYBER,
                text_color=TEXT_PRIMARY, height=34, corner_radius=10,
                command=lambda: self.on_protocol_cmd(cmd) if self.on_protocol_cmd else None,
            )
            btn.grid(row=r, column=c, padx=3, pady=3, sticky="ew")

        def add_hdr(title: str, row: int) -> None:
            lbl = ctk.CTkLabel(
                scroll, text=title, font=ctk.CTkFont(family="Consolas", size=9, weight="bold"),
                text_color=TEXT_CYAN,
            )
            lbl.grid(row=row, column=0, columnspan=2, sticky="w", padx=6, pady=(8, 3))

        curr_r = 0
        add_hdr("⚡ SYSTEM PROTOCOLS", curr_r)
        curr_r += 1
        add_btn("⚙️ Set APIs", "open api settings", curr_r, 0)
        add_btn("🎬 YouTube", "open youtube", curr_r, 1)
        curr_r += 1
        add_btn("📸 Screenshot", "take screenshot", curr_r, 0)
        add_btn("🔒 Lock PC", "lock pc", curr_r, 1)
        curr_r += 1
        add_btn("🩺 Diagnostics", "system diagnostics", curr_r, 0)
        add_btn("🔊 Vol +", "volume up", curr_r, 1)

        curr_r += 1
        add_hdr("📡 WORKSPACE & COMMS", curr_r)
        curr_r += 1
        add_btn("📬 Emails", "kitni unread emails hain", curr_r, 0)
        add_btn("⏰ Reminders", "reminders sunao", curr_r, 1)
        curr_r += 1
        add_btn("📝 Todo List", "todo list sunao", curr_r, 0)
        add_btn("📖 Contacts", "meri contact list sunao", curr_r, 1)

        curr_r += 1
        add_hdr("🛡️ SECURITY & MEDIA", curr_r)
        curr_r += 1
        add_btn("🛡️ Security", "security status", curr_r, 0)
        add_btn("🕶️ Incognito", "private mode on karo", curr_r, 1)
        curr_r += 1
        add_btn("🎵 Music", "offline gaana bajao", curr_r, 0)
        add_btn("🟢 Spotify", "spotify chalao", curr_r, 1)

    def set_core_state(self, state: str, detail_text: str = "") -> None:
        """Sets the state of the reactor canvas and status pill."""
        self.canvas_core.set_state(state)
        if detail_text:
            self.lbl_core_state.configure(text=detail_text)

    def apply_theme_palette(self, p: dict) -> None:
        """Applies theme colors to container borders, labels, and core canvas."""
        self.configure(fg_color=p["bg_card"], border_color=p["border_cyber"])
        self.canvas_core.configure(bg=p["bg_card"])
        self.canvas_core.set_theme_colors(p["accent"], p["bg_card_light"], p["accent_glow"])
