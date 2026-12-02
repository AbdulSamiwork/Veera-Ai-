"""
Cyberpunk AI API Key Configuration and Onboarding Dialog.
"""

from __future__ import annotations

import threading
from typing import Any, Callable, Optional

import customtkinter as ctk

from veera.ui.api_instructions import (
    GEMINI_GUIDE_TEXT,
    GEMINI_PORTAL_URL,
    GROQ_GUIDE_TEXT,
    GROQ_PORTAL_URL,
    load_current_api_config,
    open_portal,
    save_api_config,
    test_gemini_key,
    test_groq_key,
)
from veera.ui.canvas import (
    ACCENT_AMBER,
    ACCENT_CYAN,
    ACCENT_GREEN,
    BG_CARD,
    BG_CARD_LIGHT,
    BG_DARK,
    BORDER_CYBER,
    BORDER_GLOW,
    TEXT_MUTED,
    TEXT_PRIMARY,
)


class ApiSettingsDialog(ctk.CTkToplevel):
    """Modern modal dialog for configuring Groq and Gemini API keys."""

    def __init__(self, parent: Any, on_saved: Optional[Callable[[str], None]] = None) -> None:
        super().__init__(parent)
        self.on_saved = on_saved
        self.title("VEERA // AI API CONFIGURATION")
        self.geometry("720x680")
        self.minsize(640, 580)
        self.configure(fg_color=BG_DARK)
        self.attributes("-topmost", True)

        self.current_cfg = load_current_api_config()
        self._build_widgets()

    def _build_widgets(self) -> None:
        header = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0, height=54)
        header.pack(fill="x")
        ctk.CTkLabel(
            header, text="⚙️  NEURAL AI APIS & CREDENTIALS",
            font=ctk.CTkFont(family="Segoe UI", size=16, weight="bold"),
            text_color=ACCENT_CYAN,
        ).pack(side="left", padx=20, pady=12)

        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=12)

        # 1. Groq Section
        self._build_provider_card(
            scroll, title="1. GROQ LPU API (Sub-250ms Ultra Speed - Free)",
            accent_color="#f97316", portal_url=GROQ_PORTAL_URL,
            initial_val=self.current_cfg.get("groq_api_key", ""),
            guide_text=GROQ_GUIDE_TEXT, test_func=test_groq_key,
            attr_prefix="groq",
        )

        # 2. Gemini Section
        self._build_provider_card(
            scroll, title="2. GOOGLE GEMINI API (Vision & Intelligence - Free)",
            accent_color=ACCENT_CYAN, portal_url=GEMINI_PORTAL_URL,
            initial_val=self.current_cfg.get("gemini_api_key", ""),
            guide_text=GEMINI_GUIDE_TEXT, test_func=test_gemini_key,
            attr_prefix="gemini",
        )

        # 3. Provider Selector & Footer Save
        bottom = ctk.CTkFrame(self, fg_color=BG_CARD, height=64)
        bottom.pack(fill="x", side="bottom")

        left_sel = ctk.CTkFrame(bottom, fg_color="transparent")
        left_sel.pack(side="left", padx=16, pady=10)
        ctk.CTkLabel(left_sel, text="Active Provider:", font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=6)
        self.combo_provider = ctk.CTkComboBox(
            left_sel, values=["auto", "groq", "gemini", "ollama"], width=110,
        )
        self.combo_provider.set(self.current_cfg.get("llm_provider", "auto"))
        self.combo_provider.pack(side="left")

        self.btn_save = ctk.CTkButton(
            bottom, text="💾 Save & Apply Now",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color="#0369a1", hover_color="#0284c7", text_color="#ffffff",
            width=160, height=36, corner_radius=10, command=self._on_save_pressed,
        )
        self.btn_save.pack(side="right", padx=16, pady=12)

    def _build_provider_card(
        self, parent: Any, title: str, accent_color: str, portal_url: str,
        initial_val: str, guide_text: str, test_func: Callable[[str], tuple[bool, str]],
        attr_prefix: str,
    ) -> None:
        card = ctk.CTkFrame(parent, fg_color=BG_CARD, corner_radius=14, border_width=1, border_color=BORDER_CYBER)
        card.pack(fill="x", pady=8, padx=4)

        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.pack(fill="x", padx=14, pady=(10, 4))
        ctk.CTkLabel(top_row, text=title, font=ctk.CTkFont(size=13, weight="bold"), text_color=accent_color).pack(side="left")

        btn_portal = ctk.CTkButton(
            top_row, text="🌐 Get Free Key", font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=BG_CARD_LIGHT, hover_color="#1e293b", text_color=ACCENT_CYAN,
            border_width=1, border_color=BORDER_CYBER, height=26, width=120,
            command=lambda: open_portal(portal_url),
        )
        btn_portal.pack(side="right")

        entry_row = ctk.CTkFrame(card, fg_color="transparent")
        entry_row.pack(fill="x", padx=14, pady=4)

        entry = ctk.CTkEntry(
            entry_row, placeholder_text=f"Paste your {attr_prefix.capitalize()} API Key here...",
            show="*", font=ctk.CTkFont(family="Consolas", size=12), height=34,
        )
        entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        if initial_val:
            entry.insert(0, initial_val)
        setattr(self, f"entry_{attr_prefix}", entry)

        btn_show = ctk.CTkButton(
            entry_row, text="👁️", width=34, height=34, fg_color=BG_CARD_LIGHT,
            command=lambda e=entry: e.configure(show="" if e.cget("show") == "*" else "*"),
        )
        btn_show.pack(side="left", padx=(0, 6))

        lbl_status = ctk.CTkLabel(card, text="Ready", font=ctk.CTkFont(size=11), text_color=TEXT_MUTED)
        lbl_status.pack(anchor="w", padx=16, pady=(0, 4))
        setattr(self, f"lbl_{attr_prefix}_status", lbl_status)

        def _run_test() -> None:
            lbl_status.configure(text="⏳ Testing connection...", text_color=ACCENT_AMBER)
            key_val = entry.get().strip()

            def _bg() -> None:
                ok, msg = test_func(key_val)
                color = ACCENT_GREEN if ok else "#ef4444"
                self.after(0, lambda: lbl_status.configure(text=("✅ " if ok else "❌ ") + msg, text_color=color))

            threading.Thread(target=_bg, daemon=True).start()

        btn_test = ctk.CTkButton(
            entry_row, text="⚡ Test", width=70, height=34, fg_color="#1e3a8a", hover_color="#2563eb",
            command=_run_test,
        )
        btn_test.pack(side="left")

        guide_box = ctk.CTkTextbox(card, height=105, font=ctk.CTkFont(family="Segoe UI", size=11), fg_color="#09142b")
        guide_box.pack(fill="x", padx=14, pady=(4, 10))
        guide_box.insert("0.0", guide_text)
        guide_box.configure(state="disabled")

    def _on_save_pressed(self) -> None:
        groq_k = getattr(self, "entry_groq").get().strip()
        gemini_k = getattr(self, "entry_gemini").get().strip()
        prov = self.combo_provider.get().strip()
        saved = save_api_config(groq_k, gemini_k, prov)
        if saved:
            self.btn_save.configure(text="✅ Saved!", fg_color="#16a34a")
            if self.on_saved:
                self.on_saved(f"API settings updated. Active provider: {prov.upper()}.")
            self.after(1000, self.destroy)
        else:
            self.btn_save.configure(text="❌ Error", fg_color="#dc2626")
