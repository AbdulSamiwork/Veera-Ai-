"""
Command Input Bar and Prompt Chips Component.

Provides keyboard command input, history cycling, quick prompt shortcuts, and execution triggers.
"""

from __future__ import annotations

from typing import Any, Callable, List, Optional
import customtkinter as ctk

from veera.ui.canvas import (
    BG_CARD_LIGHT, BG_CARD_HOVER, BORDER_CYBER, ACCENT_CYAN,
    TEXT_PRIMARY, TEXT_MUTED,
)


class InputBarComponent(ctk.CTkFrame):
    """Bottom input bar and prompt chips container for right column."""

    def __init__(
        self,
        parent: Any,
        on_submit: Optional[Callable[[str], None]] = None,
        on_chip_click: Optional[Callable[[str], None]] = None,
    ) -> None:
        super().__init__(parent, fg_color="transparent")
        self.on_submit = on_submit
        self.on_chip_click = on_chip_click

        self.cmd_history: List[str] = []
        self.cmd_history_idx: int = -1

        self._build_prompt_chips()
        self._build_input_box()

    def _build_prompt_chips(self) -> None:
        chips_frame = ctk.CTkFrame(self, fg_color="transparent")
        chips_frame.pack(fill="x", padx=18, pady=(0, 8))

        lbl_chips = ctk.CTkLabel(
            chips_frame, text="PROMPTS:",
            font=ctk.CTkFont(family="Consolas", size=10, weight="bold"),
            text_color=TEXT_MUTED,
        )
        lbl_chips.pack(side="left", padx=(0, 8))

        suggestions = [
            ("🕒 Time", "what is the time"),
            ("🌤️ Weather", "aaj ka mausam kaisa hai"),
            ("🩺 Diagnostics", "system diagnostics"),
            ("🎵 Music", "offline gaana bajao"),
            ("📬 Emails", "kitni unread emails hain"),
            ("🛡️ Security", "security status"),
        ]
        for label, cmd_text in suggestions:
            btn_chip = ctk.CTkButton(
                chips_frame, text=label,
                font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                fg_color=BG_CARD_LIGHT, hover_color=BG_CARD_HOVER,
                border_width=1, border_color=BORDER_CYBER,
                text_color=TEXT_PRIMARY, height=28, corner_radius=14,
                command=lambda c=cmd_text: self.on_chip_click(c) if self.on_chip_click else None,
            )
            btn_chip.pack(side="left", padx=4)

    def _build_input_box(self) -> None:
        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(fill="x", padx=18, pady=(0, 14))

        self.entry_cmd = ctk.CTkEntry(
            input_frame,
            placeholder_text="Enter command or speak aloud ('Friday' / 'Veera')... (↑/↓ history)",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            fg_color="#091329", border_color=BORDER_CYBER, text_color=TEXT_PRIMARY,
            height=46, corner_radius=12,
        )
        self.entry_cmd.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_cmd.bind("<Return>", lambda e: self._handle_submit())
        self.entry_cmd.bind("<Up>", self._on_history_up)
        self.entry_cmd.bind("<Down>", self._on_history_down)

        btn_send = ctk.CTkButton(
            input_frame, text="EXECUTE ↵",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            fg_color=ACCENT_CYAN, hover_color="#38bdf8", text_color="#000000",
            width=100, height=46, corner_radius=12,
            command=self._handle_submit,
        )
        btn_send.pack(side="right")

    def _handle_submit(self) -> None:
        cmd = self.entry_cmd.get().strip()
        if not cmd:
            return
        if cmd not in self.cmd_history:
            self.cmd_history.append(cmd)
        self.cmd_history_idx = -1
        self.entry_cmd.delete(0, "end")
        if self.on_submit:
            self.on_submit(cmd)

    def _on_history_up(self, event: Any = None) -> str:
        if not self.cmd_history:
            return "break"
        if self.cmd_history_idx == -1:
            self.cmd_history_idx = len(self.cmd_history) - 1
        elif self.cmd_history_idx > 0:
            self.cmd_history_idx -= 1
        self.entry_cmd.delete(0, "end")
        self.entry_cmd.insert(0, self.cmd_history[self.cmd_history_idx])
        return "break"

    def _on_history_down(self, event: Any = None) -> str:
        if not self.cmd_history or self.cmd_history_idx == -1:
            return "break"
        if self.cmd_history_idx < len(self.cmd_history) - 1:
            self.cmd_history_idx += 1
            self.entry_cmd.delete(0, "end")
            self.entry_cmd.insert(0, self.cmd_history[self.cmd_history_idx])
        else:
            self.cmd_history_idx = -1
            self.entry_cmd.delete(0, "end")
        return "break"
