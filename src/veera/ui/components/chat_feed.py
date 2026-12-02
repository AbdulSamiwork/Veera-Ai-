"""
Conversation Stream and Message Cards Feed Component.

Renders cyberpunk conversational chat bubble cards and stream management controls.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, List
import customtkinter as ctk

from veera.ui.canvas import (
    TEXT_CYAN, TEXT_MUTED, BORDER_CYBER,
)


class ChatFeedComponent(ctk.CTkFrame):
    """Right-column chat message feed container."""

    def __init__(self, parent: Any) -> None:
        super().__init__(parent, fg_color="transparent")
        self.message_cards: List[Any] = []

        feed_header = ctk.CTkFrame(self, fg_color="transparent")
        feed_header.pack(fill="x", padx=18, pady=(14, 6))

        lbl_feed = ctk.CTkLabel(
            feed_header, text="NEURAL FEED & CONVERSATION STREAM",
            font=ctk.CTkFont(family="Consolas", size=11, weight="bold"),
            text_color=TEXT_CYAN,
        )
        lbl_feed.pack(side="left")

        self.lbl_mic_indicator = ctk.CTkLabel(
            feed_header, text="● MULTI-DIALECT STT ACTIVE",
            font=ctk.CTkFont(family="Consolas", size=10, weight="bold"),
            text_color="#10b981",
        )
        self.lbl_mic_indicator.pack(side="left", padx=14)

        btn_clear = ctk.CTkButton(
            feed_header, text="Clear Stream",
            font=ctk.CTkFont(size=11),
            fg_color="transparent", hover_color="#111c38",
            text_color=TEXT_MUTED, width=86, height=26,
            border_width=1, border_color=BORDER_CYBER,
            command=self.clear_transcript,
        )
        btn_clear.pack(side="right")

        self.feed_scroll = ctk.CTkScrollableFrame(
            self, fg_color="#030611", corner_radius=14, border_width=1, border_color="#0e172e"
        )
        self.feed_scroll.pack(fill="both", expand=True, padx=18, pady=(0, 8))

    def append_message_card(self, sender: str, text: str) -> None:
        """Appends a styled chat card to the feed."""
        try:
            ts = datetime.now().strftime("%H:%M:%S")
            s = sender.upper()

            if s == "BOSS":
                card_bg, border_col, badge_text, badge_fg, txt_col = "#0c1f3d", "#0284c7", "👤 BOSS", "#38bdf8", "#ffffff"
                anchor_side, card_padx = "right", (40, 6)
            elif s in ("FRIDAY", "VEERA"):
                card_bg, border_col, badge_text, badge_fg, txt_col = "#08162e", "#10b981", "⚡ VEERA", "#34d399", "#f1f5f9"
                anchor_side, card_padx = "left", (6, 40)
            elif s in ("TIP", "WARNING", "HINT"):
                card_bg, border_col, badge_text, badge_fg, txt_col = "#1b190f", "#b45309", "💡 PROTOCOL", "#fbbf24", "#fef3c7"
                anchor_side, card_padx = "center", (20, 20)
            else:
                card_bg, border_col, badge_text, badge_fg, txt_col = "#0a1021", "#1e2c4d", "⚙️ SYSTEM", "#818cf8", "#cbd5e1"
                anchor_side, card_padx = "center", (20, 20)

            row_frame = ctk.CTkFrame(self.feed_scroll, fg_color="transparent")
            row_frame.pack(fill="x", pady=4, padx=card_padx)

            card = ctk.CTkFrame(row_frame, fg_color=card_bg, corner_radius=12, border_width=1, border_color=border_col)
            if anchor_side == "right":
                card.pack(side="right", fill="x", expand=True)
            elif anchor_side == "left":
                card.pack(side="left", fill="x", expand=True)
            else:
                card.pack(fill="x")

            header_bar = ctk.CTkFrame(card, fg_color="transparent")
            header_bar.pack(fill="x", padx=10, pady=(6, 2))

            lbl_badge = ctk.CTkLabel(
                header_bar, text=badge_text,
                font=ctk.CTkFont(family="Consolas", size=10, weight="bold"), text_color=badge_fg,
            )
            lbl_badge.pack(side="left")

            lbl_time = ctk.CTkLabel(
                header_bar, text=ts, font=ctk.CTkFont(family="Consolas", size=9), text_color=TEXT_MUTED,
            )
            lbl_time.pack(side="right")

            lbl_content = ctk.CTkLabel(
                card, text=text, font=ctk.CTkFont(family="Segoe UI", size=12),
                text_color=txt_col, justify="left", wraplength=520,
            )
            lbl_content.pack(fill="x", padx=12, pady=(0, 8), anchor="w")

            self.message_cards.append(row_frame)
            if len(self.message_cards) > 100:
                oldest = self.message_cards.pop(0)
                try:
                    oldest.destroy()
                except Exception:
                    pass

            self.after(50, self.scroll_to_bottom)
        except Exception:
            pass

    def scroll_to_bottom(self) -> None:
        try:
            self.feed_scroll._parent_canvas.yview_moveto(1.0)
        except Exception:
            pass

    def clear_transcript(self) -> None:
        for card in self.message_cards:
            try:
                card.destroy()
            except Exception:
                pass
        self.message_cards.clear()
        self.append_message_card("SYSTEM", "Stream cleared.")
