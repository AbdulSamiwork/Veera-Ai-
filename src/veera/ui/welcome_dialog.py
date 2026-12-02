"""
First-Run Welcome, Usage Guide, and API Setup Instructions Dialog.
"""

from __future__ import annotations

import json
import os
from typing import Any, Callable, Optional

import customtkinter as ctk

from veera.ui.api_instructions import GEMINI_PORTAL_URL, GROQ_PORTAL_URL, open_portal
from veera.ui.canvas import (
    ACCENT_AMBER,
    ACCENT_CYAN,
    ACCENT_GREEN,
    BG_CARD,
    BG_CARD_LIGHT,
    BG_DARK,
    BORDER_CYBER,
    TEXT_MUTED,
    TEXT_PRIMARY,
)
from veera.utils.paths import get_config_path


def is_onboarding_completed() -> bool:
    """Returns True if the user has already completed or dismissed the welcome guide."""
    config_path = get_config_path("config.json")
    if os.path.isfile(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as file:
                data = json.load(file)
                return bool(data.get("onboarding_completed", False))
        except Exception:
            pass
    return False


def set_onboarding_completed(completed: bool = True) -> None:
    """Persists the onboarding_completed flag in config.json."""
    config_path = get_config_path("config.json")
    data = {}
    if os.path.isfile(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except Exception:
            data = {}
    data["onboarding_completed"] = completed
    try:
        with open(config_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
    except OSError:
        pass


class WelcomeGuideDialog(ctk.CTkToplevel):
    """Interactive onboarding popup explaining Veera usage and API setup."""

    def __init__(
        self,
        parent: Any,
        on_open_api: Optional[Callable[[], None]] = None,
        on_open_email: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(parent)
        self.on_open_api = on_open_api
        self.on_open_email = on_open_email

        self.title("VEERA // WELCOME & SETUP GUIDE")
        self.geometry("780x680")
        self.minsize(680, 580)
        self.configure(fg_color=BG_DARK)
        self.attributes("-topmost", True)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self._build_ui()

    def _build_ui(self) -> None:
        # Top Header Banner
        header = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0, height=74)
        header.pack(fill="x")
        header.pack_propagate(False)

        title_wrap = ctk.CTkFrame(header, fg_color="transparent")
        title_wrap.pack(side="left", padx=22, pady=12)

        ctk.CTkLabel(
            title_wrap,
            text="🚀  WELCOME TO VEERA / FRIDAY AI ASSISTANT",
            font=ctk.CTkFont(family="Segoe UI", size=18, weight="bold"),
            text_color=ACCENT_CYAN,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_wrap,
            text="Quick Start Guide  •  Istimaal ka Tariqa  •  Free API Setup Instructions",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=TEXT_MUTED,
        ).pack(anchor="w")

        # Tabbed Navigation
        self.tabs = ctk.CTkTabview(
            self,
            fg_color=BG_CARD,
            segmented_button_fg_color=BG_CARD_LIGHT,
            segmented_button_selected_color="#0369a1",
            segmented_button_selected_hover_color="#0284c7",
            segmented_button_unselected_color=BG_CARD_LIGHT,
            border_width=1,
            border_color=BORDER_CYBER,
            corner_radius=12,
        )
        self.tabs.pack(fill="both", expand=True, padx=18, pady=(12, 8))

        tab_usage = self.tabs.add("1. 📖 How to Use (Istimaal)")
        tab_api = self.tabs.add("2. 🔑 API Setup (Free AI)")
        tab_tips = self.tabs.add("3. ⚡ Features & Tips")

        self._build_usage_tab(tab_usage)
        self._build_api_tab(tab_api)
        self._build_tips_tab(tab_tips)

        # Bottom Action Bar
        footer = ctk.CTkFrame(self, fg_color=BG_CARD, height=66, corner_radius=0)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        self.dont_show_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            footer,
            text="Don't show automatically on next startup",
            font=ctk.CTkFont(family="Segoe UI", size=11),
            text_color=TEXT_MUTED,
            variable=self.dont_show_var,
            checkbox_width=18,
            checkbox_height=18,
            border_color=BORDER_CYBER,
        ).pack(side="left", padx=20)

        ctk.CTkButton(
            footer,
            text="🚀 Start Using Veera",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            fg_color="#16a34a",
            hover_color="#15803d",
            text_color="#ffffff",
            width=170,
            height=38,
            corner_radius=10,
            command=self._on_close,
        ).pack(side="right", padx=(8, 20), pady=14)

        ctk.CTkButton(
            footer,
            text="⚙️ Setup API Keys Now",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            fg_color="#0369a1",
            hover_color="#0284c7",
            text_color="#ffffff",
            width=170,
            height=38,
            corner_radius=10,
            command=self._on_open_api_clicked,
        ).pack(side="right", padx=6, pady=14)

    def _add_card(self, parent: Any, title: str, accent: str, body: str) -> ctk.CTkFrame:
        card = ctk.CTkFrame(
            parent, fg_color=BG_DARK, corner_radius=10, border_width=1, border_color=BORDER_CYBER
        )
        card.pack(fill="x", pady=6, padx=6)

        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=accent,
        ).pack(anchor="w", padx=14, pady=(10, 4))

        ctk.CTkLabel(
            card,
            text=body,
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color=TEXT_PRIMARY,
            justify="left",
            wraplength=670,
        ).pack(anchor="w", padx=14, pady=(0, 10))
        return card

    def _build_usage_tab(self, parent: Any) -> None:
        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        self._add_card(
            scroll,
            "🎙️ 1. Voice Wake-Up & Sleep Mode (Awaz se Control)",
            ACCENT_CYAN,
            "• Wake Up: Assistant ko jagane ke liye bolein: 'Hey Friday', 'Friday', 'Suno Friday', ya 'Hey Veera'.\n"
            "• Follow-Up Mode: Command poori hone ke baad Friday kuch seconds wait karta hai taake aap agla sawal bina wake word ke pooch sakein.\n"
            "• Sleep / Standby Mode: Wapas sleep mode mein bhejne ke liye bolein: 'So jao', 'Go to sleep', 'Bas Friday', ya 'Thank you'.\n"
            "• Instant Wake: Sleep mode se bhi 'Friday' bolte hi foran wake up ho jata hai.",
        )

        self._add_card(
            scroll,
            "💬 2. Text Chat, Quick Chips & Shortcuts",
            ACCENT_GREEN,
            "• Agar aap bolna nahi chahte to neeche text bar mein type kar ke Enter dabayein (English ya Roman Urdu dono chalti hain).\n"
            "• Left panel par diye gaye Protocol buttons aur Quick Chips se 1-click commands chalayein.\n"
            "• Keyboard Shortcut: Ctrl + K daba kar Command Palette khol sakte hain.\n"
            "• Background Mode: Window close (X) karne par Veera band nahi hoti balke System Tray mein chali jati hai aur background mein sunti rehti hai.",
        )

        self._add_card(
            scroll,
            "🗣️ 3. Example Voice / Text Commands",
            ACCENT_AMBER,
            "• Apps & Web:  'Open Chrome'  |  'YouTube kholo'  |  'Calculator chalu karo'  |  'Google python tutorials'\n"
            "• System Control:  'Volume 50% karo'  |  'Brightness barhao'  |  'Screenshot lo'  |  'Battery kitni hai'\n"
            "• Music & Media:  'Play music'  |  'Next song'  |  'Pause'\n"
            "• Smart AI & Vision:  'Screen par kya dikh raha hai?'  |  'Mujhe ek Python script likh kar do'",
        )

    def _build_api_tab(self, parent: Any) -> None:
        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        self._add_card(
            scroll,
            "ℹ️ API Key Kyun Zaroori Hai? (Important)",
            ACCENT_AMBER,
            "• Basic PC commands (apps kholna, volume, brightness, music, reminders) BINA API key ke bhi kaam karte hain.\n"
            "• Smart AI Jawabat, Chatting, Coding help, aur Screen Vision ke liye Groq ya Google Gemini ki FREE API key lagani hoti hai.\n"
            "• Aap dono ya kisi ek ki key laga sakte hain — dono 100% muft (Free tier) hain.",
        )

        groq_card = self._add_card(
            scroll,
            "⚡ Option A: Groq API Key (Sab se Fast — Recommended)",
            "#f97316",
            "1. Neeche 'Open Groq Console' button par click karein (console.groq.com/keys).\n"
            "2. Google ya GitHub account se free Sign In karein.\n"
            "3. 'Create API Key' par click karein, koi bhi naam dein (e.g. Veera) aur Create dabayein.\n"
            "4. Key copy karein (gsk_... se shuru hoti hai).\n"
            "5. App mein upar '⚙️ APIs' button khol kar Groq box mein paste karein aur 'Save & Apply Now' dabayein.",
        )
        ctk.CTkButton(
            groq_card,
            text="🌐 Open Groq Console (Free Key)",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            fg_color="#9a3412",
            hover_color="#c2410c",
            height=30,
            command=lambda: open_portal(GROQ_PORTAL_URL),
        ).pack(anchor="w", padx=14, pady=(0, 10))

        gemini_card = self._add_card(
            scroll,
            "🧠 Option B: Google Gemini API Key (Vision + AI)",
            ACCENT_CYAN,
            "1. Neeche 'Open Google AI Studio' button par click karein (aistudio.google.com/app/apikey).\n"
            "2. Apne Google account se Sign In karein.\n"
            "3. 'Create API key' -> 'Create API key in new project' par click karein.\n"
            "4. Generated key copy karein (AIzaSy... se shuru hoti hai).\n"
            "5. App mein '⚙️ APIs' khol kar Gemini box mein paste karein, '⚡ Test' se check karein aur Save karein.",
        )
        ctk.CTkButton(
            gemini_card,
            text="🌐 Open Google AI Studio (Free Key)",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            fg_color="#0369a1",
            hover_color="#0284c7",
            height=30,
            command=lambda: open_portal(GEMINI_PORTAL_URL),
        ).pack(anchor="w", padx=14, pady=(0, 10))

    def _build_tips_tab(self, parent: Any) -> None:
        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        email_card = self._add_card(
            scroll,
            "📧 Email Integration Setup",
            "#38bdf8",
            "• Agar aap voice se emails check ya send karna chahte hain to upar '📧 Mail' button par click karein.\n"
            "• Apna Gmail address aur Google App Password enter karein (normal password ki jagah 16-digit App Password use hota hai).",
        )
        if self.on_open_email:
            ctk.CTkButton(
                email_card,
                text="📧 Open Email Settings",
                font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
                fg_color=BG_CARD_LIGHT,
                hover_color="#1e293b",
                border_width=1,
                border_color=BORDER_CYBER,
                height=28,
                command=self._on_open_email_clicked,
            ).pack(anchor="w", padx=14, pady=(0, 10))

        self._add_card(
            scroll,
            "🎨 Themes, Pin & Help Menu",
            "#a855f7",
            "• 🎨 Theme: Upar Theme button se HUD ka color theme (Cyan, Emerald, Crimson, etc.) change kar sakte hain.\n"
            "• Pin: 'Pin' checkbox tick karne se Veera window hamesha baqi apps ke upar rehti hai.\n"
            "• ❓ Guide: Aap jab chahein upar '❓ Guide' button par click kar ke ya chat mein 'help' likh kar yeh guide dobara khol sakte hain.",
        )

    def _save_preference_if_checked(self) -> None:
        if self.dont_show_var.get():
            set_onboarding_completed(True)

    def _on_open_api_clicked(self) -> None:
        self._save_preference_if_checked()
        self.destroy()
        if self.on_open_api:
            self.on_open_api()

    def _on_open_email_clicked(self) -> None:
        self._save_preference_if_checked()
        self.destroy()
        if self.on_open_email:
            self.on_open_email()

    def _on_close(self) -> None:
        self._save_preference_if_checked()
        self.destroy()
