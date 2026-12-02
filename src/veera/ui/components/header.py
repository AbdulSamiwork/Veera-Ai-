"""
Dashboard Header Component.

Renders application branding, status badge, Always-On-Top toggle, API Settings launcher,
Email Settings launcher, Command Palette trigger, and Theme Cycler.
"""

from __future__ import annotations

from typing import Any, Callable, Optional
import customtkinter as ctk

from veera.ui.canvas import (
    ACCENT_CYAN,
    BG_CARD,
    BG_CARD_LIGHT,
    BORDER_CYBER,
    BORDER_GLOW,
    TEXT_MUTED,
)


class HeaderComponent(ctk.CTkFrame):
    """Header bar component for Friday Dashboard."""

    def __init__(
        self,
        parent: Any,
        logo_image: Optional[ctk.CTkImage] = None,
        on_toggle_pin: Optional[Callable[[bool], None]] = None,
        on_open_api_settings: Optional[Callable[[], None]] = None,
        on_open_email_settings: Optional[Callable[[], None]] = None,
        on_open_palette: Optional[Callable[[], None]] = None,
        on_cycle_theme: Optional[Callable[[], None]] = None,
        on_open_guide: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(parent, fg_color="transparent", corner_radius=0)
        self.on_toggle_pin = on_toggle_pin
        self.on_open_api_settings = on_open_api_settings
        self.on_open_email_settings = on_open_email_settings
        self.on_open_palette = on_open_palette
        self.on_cycle_theme = on_cycle_theme
        self.on_open_guide = on_open_guide

        header = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0, height=64)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left", padx=20, pady=12)

        if logo_image:
            lbl_icon = ctk.CTkLabel(title_box, text="", image=logo_image)
            lbl_icon.pack(side="left", padx=(0, 12))

        self.lbl_logo = ctk.CTkLabel(
            title_box,
            text="VEERA // FRIDAY",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=ACCENT_CYAN,
        )
        self.lbl_logo.pack(side="left")

        lbl_sub = ctk.CTkLabel(
            title_box,
            text="  [QUANTUM AI HUD v2.5]",
            font=ctk.CTkFont(family="Consolas", size=11, weight="bold"),
            text_color=TEXT_MUTED,
        )
        lbl_sub.pack(side="left")

        right_box = ctk.CTkFrame(header, fg_color="transparent")
        right_box.pack(side="right", padx=16, pady=12)

        self.btn_palette = ctk.CTkButton(
            right_box,
            text="⌘ Ctrl+K",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            fg_color=BG_CARD_LIGHT,
            hover_color="#1e293b",
            text_color="#a855f7",
            border_width=1,
            border_color=BORDER_CYBER,
            width=72,
            height=28,
            corner_radius=8,
            command=lambda: self.on_open_palette() if self.on_open_palette else None,
        )
        self.btn_palette.pack(side="left", padx=(0, 5))

        self.btn_theme = ctk.CTkButton(
            right_box,
            text="🎨 Theme",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            fg_color=BG_CARD_LIGHT,
            hover_color="#1e293b",
            text_color="#f59e0b",
            border_width=1,
            border_color=BORDER_CYBER,
            width=66,
            height=28,
            corner_radius=8,
            command=lambda: self.on_cycle_theme() if self.on_cycle_theme else None,
        )
        self.btn_theme.pack(side="left", padx=(0, 5))

        self.btn_api = ctk.CTkButton(
            right_box,
            text="⚙️ APIs",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            fg_color=BG_CARD_LIGHT,
            hover_color="#1e293b",
            text_color=ACCENT_CYAN,
            border_width=1,
            border_color=BORDER_CYBER,
            width=62,
            height=28,
            corner_radius=8,
            command=lambda: self.on_open_api_settings() if self.on_open_api_settings else None,
        )
        self.btn_api.pack(side="left", padx=(0, 5))

        self.btn_email = ctk.CTkButton(
            right_box,
            text="📧 Mail",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            fg_color=BG_CARD_LIGHT,
            hover_color="#1e293b",
            text_color="#38bdf8",
            border_width=1,
            border_color=BORDER_CYBER,
            width=62,
            height=28,
            corner_radius=8,
            command=lambda: self.on_open_email_settings() if self.on_open_email_settings else None,
        )
        self.btn_email.pack(side="left", padx=(0, 5))

        self.btn_guide = ctk.CTkButton(
            right_box,
            text="❓ Guide",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            fg_color=BG_CARD_LIGHT,
            hover_color="#1e293b",
            text_color="#22c55e",
            border_width=1,
            border_color=BORDER_CYBER,
            width=66,
            height=28,
            corner_radius=8,
            command=lambda: self.on_open_guide() if self.on_open_guide else None,
        )
        self.btn_guide.pack(side="left", padx=(0, 8))

        self.status_badge = ctk.CTkLabel(
            right_box,
            text="● STANDBY",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            fg_color="#0b1736",
            text_color=ACCENT_CYAN,
            corner_radius=14,
            padx=14,
            pady=5,
        )
        self.status_badge.pack(side="left", padx=(0, 8))

        self.pin_var = ctk.BooleanVar(value=False)
        self.btn_pin = ctk.CTkCheckBox(
            right_box,
            text="Pin",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=TEXT_MUTED,
            variable=self.pin_var,
            command=lambda: self.on_toggle_pin(self.pin_var.get()) if self.on_toggle_pin else None,
            checkbox_width=16,
            checkbox_height=16,
            border_color=BORDER_CYBER,
            hover_color="#0284c7",
            fg_color=BORDER_GLOW,
        )
        self.btn_pin.pack(side="left")

        self.divider = ctk.CTkFrame(self, fg_color=BORDER_CYBER, height=1, corner_radius=0)
        self.divider.pack(fill="x")

    def apply_theme_palette(self, p: dict) -> None:
        """Dynamically updates header colors to reflect active theme."""
        self.lbl_logo.configure(text_color=p["accent"])
        self.btn_api.configure(text_color=p["accent"], border_color=p["border_cyber"])
        self.btn_email.configure(text_color=p["accent_glow"], border_color=p["border_cyber"])
        self.btn_theme.configure(text_color=p["accent"], border_color=p["border_cyber"])
        self.btn_palette.configure(text_color=p["accent_glow"], border_color=p["border_cyber"])
        self.divider.configure(fg_color=p["border_cyber"])

    def update_status(self, label: str, fg_col: str, bg_col: str) -> None:
        """Updates the status badge color and text."""
        self.status_badge.configure(text=label, text_color=fg_col, fg_color=bg_col)
