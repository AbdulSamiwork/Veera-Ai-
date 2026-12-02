"""
Spotlight Command Palette (Ctrl+K) for Rapid Keyboard Protocol Execution.
"""

from __future__ import annotations

from typing import Any, Callable, List, Optional, Tuple
import customtkinter as ctk

from veera.ui.canvas import (
    ACCENT_CYAN,
    BG_CARD,
    BG_CARD_LIGHT,
    BG_DARK,
    BORDER_CYBER,
    TEXT_MUTED,
    TEXT_PRIMARY,
)

PALETTE_COMMANDS: List[Tuple[str, str, str]] = [
    ("🎬 YouTube Hub", "Launch YouTube in default browser", "open youtube"),
    ("📬 Unread Emails", "Check unread messages in inbox", "kitni unread emails hain"),
    ("📧 Email Configuration", "Configure IMAP/SMTP credentials & App Password", "open email settings"),
    ("⚙️ AI API Settings", "Configure Gemini & Groq LLM API keys", "open api settings"),
    ("📸 Desktop Screenshot", "Capture full-screen display snapshot", "take screenshot"),
    ("🔒 Lock Workstation", "Secure and lock Windows desktop immediately", "lock pc"),
    ("🩺 System Diagnostics", "Telemetry report on CPU, RAM, battery, & net", "system diagnostics"),
    ("🔊 Increase Volume", "Step system master audio volume up", "volume up"),
    ("🔉 Decrease Volume", "Step system master audio volume down", "volume down"),
    ("🎵 Offline Music", "Shuffle and stream local audio library", "offline gaana bajao"),
    ("🟢 Spotify Client", "Launch or focus desktop Spotify app", "spotify chalao"),
    ("📝 Todo List", "Read active pending tasks from memory", "todo list sunao"),
    ("⏰ Active Reminders", "Inspect scheduled alert reminders", "reminders sunao"),
    ("📖 Contact Directory", "List synchronized voice contacts", "meri contact list sunao"),
    ("🛡️ Sentinel Status", "Check USB and network security sentinels", "security status"),
    ("🕶️ Incognito Mode", "Toggle private non-persistent session", "private mode on karo"),
    ("🕒 Check System Time", "Synthesize current local time", "what is the time"),
    ("🌤️ Weather Forecast", "Retrieve live local atmospheric weather", "aaj ka mausam kaisa hai"),
]


class CommandPalette(ctk.CTkToplevel):
    """Fuzzy-search command palette overlay modal triggered by Ctrl+K."""

    def __init__(self, parent: Any, on_select_cmd: Callable[[str], None]) -> None:
        super().__init__(parent)
        self.on_select_cmd = on_select_cmd
        self.title("Veera Command Palette")
        self.geometry("580x420")
        self.resizable(False, False)
        self.configure(fg_color=BG_DARK)
        self.attributes("-topmost", True)
        self.grab_set()

        self.filtered: List[Tuple[str, str, str]] = list(PALETTE_COMMANDS)
        self.selected_idx = 0
        self.item_buttons: List[ctk.CTkButton] = []

        self._build_ui()
        self.bind("<Escape>", lambda e: self.destroy())
        self.bind("<Up>", self._on_arrow_up)
        self.bind("<Down>", self._on_arrow_down)
        self.bind("<Return>", self._on_enter)

    def _build_ui(self) -> None:
        search_box = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0, height=52)
        search_box.pack(fill="x", padx=0, pady=0)

        self.search_entry = ctk.CTkEntry(
            search_box,
            placeholder_text="Type command name, protocol, or keyword... (Esc to close)",
            font=ctk.CTkFont(family="Segoe UI", size=13),
            fg_color="#091329",
            border_color=BORDER_CYBER,
            text_color=TEXT_PRIMARY,
            height=38,
        )
        self.search_entry.pack(fill="x", padx=12, pady=7)
        self.search_entry.focus_set()
        self.search_entry.bind("<KeyRelease>", self._on_search_changed)

        self.scroll_list = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_list.pack(fill="both", expand=True, padx=10, pady=8)

        self._render_items()

    def _on_search_changed(self, event: Any) -> None:
        query = self.search_entry.get().strip().lower()
        if not query:
            self.filtered = list(PALETTE_COMMANDS)
        else:
            self.filtered = [
                item for item in PALETTE_COMMANDS
                if query in item[0].lower() or query in item[1].lower() or query in item[2].lower()
            ]
        self.selected_idx = 0
        self._render_items()

    def _render_items(self) -> None:
        for widget in self.scroll_list.winfo_children():
            widget.destroy()
        self.item_buttons.clear()

        if not self.filtered:
            ctk.CTkLabel(
                self.scroll_list,
                text="No matching protocols found.",
                font=ctk.CTkFont(family="Segoe UI", size=12),
                text_color=TEXT_MUTED,
            ).pack(pady=20)
            return

        for idx, (title, desc, cmd) in enumerate(self.filtered):
            is_active = (idx == self.selected_idx)
            btn = ctk.CTkButton(
                self.scroll_list,
                text=f"{title}\n  {desc}",
                font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold" if is_active else "normal"),
                fg_color="#10254c" if is_active else BG_CARD_LIGHT,
                hover_color="#1a3b78",
                border_width=1,
                border_color=ACCENT_CYAN if is_active else BORDER_CYBER,
                text_color="#ffffff" if is_active else TEXT_PRIMARY,
                anchor="w",
                height=42,
                corner_radius=8,
                command=lambda c=cmd: self._execute_and_close(c),
            )
            btn.pack(fill="x", pady=2)
            self.item_buttons.append(btn)

    def _on_arrow_up(self, event: Any) -> None:
        if self.filtered:
            self.selected_idx = (self.selected_idx - 1) % len(self.filtered)
            self._render_items()

    def _on_arrow_down(self, event: Any) -> None:
        if self.filtered:
            self.selected_idx = (self.selected_idx + 1) % len(self.filtered)
            self._render_items()

    def _on_enter(self, event: Any) -> None:
        if self.filtered and 0 <= self.selected_idx < len(self.filtered):
            cmd = self.filtered[self.selected_idx][2]
            self._execute_and_close(cmd)

    def _execute_and_close(self, cmd: str) -> None:
        self.destroy()
        self.on_select_cmd(cmd)
