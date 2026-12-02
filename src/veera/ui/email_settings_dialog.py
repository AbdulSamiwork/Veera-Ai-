"""
Cyberpunk-Themed Email Credentials and Provider Configuration Dialog.
"""

from __future__ import annotations

import threading
from typing import Any, Callable, Optional
import customtkinter as ctk

from veera.services.email_verifier import test_full_email_configuration
from veera.ui.canvas import (
    ACCENT_CYAN,
    BG_CARD,
    BG_CARD_LIGHT,
    BG_DARK,
    BORDER_CYBER,
    BORDER_GLOW,
    TEXT_MUTED,
)
from veera.ui.email_instructions import (
    PROVIDER_PRESETS,
    load_email_settings,
    open_portal,
    save_email_settings,
)


class EmailSettingsDialog(ctk.CTkToplevel):
    """Modal dialog for dynamic email provider and App Password configuration."""

    def __init__(self, parent: Any, on_saved: Optional[Callable[[], None]] = None) -> None:
        super().__init__(parent)
        self.on_saved = on_saved
        self.title("Veera — Email Configuration")
        self.geometry("520x630")
        self.resizable(False, False)
        self.configure(fg_color=BG_DARK)
        self.attributes("-topmost", True)
        self.grab_set()

        self._current_settings = load_email_settings()
        self._build_ui()
        self._load_current_values()

    def _build_ui(self) -> None:
        top = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0, height=48)
        top.pack(fill="x")
        ctk.CTkLabel(
            top,
            text="📧 EMAIL & NOTIFICATIONS SETUP",
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            text_color=ACCENT_CYAN,
        ).pack(side="left", padx=16, pady=10)

        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=14, pady=10)

        ctk.CTkLabel(body, text="Provider:", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"), text_color="#e2e8f0").pack(anchor="w")
        self.cmb_provider = ctk.CTkComboBox(body, values=list(PROVIDER_PRESETS.keys()), command=self._on_provider_changed, fg_color=BG_CARD, border_color=BORDER_CYBER, height=30)
        self.cmb_provider.pack(fill="x", pady=(2, 6))

        self.lbl_guide = ctk.CTkLabel(body, text="", font=ctk.CTkFont(family="Consolas", size=10), text_color=TEXT_MUTED, justify="left", anchor="w", wraplength=460, fg_color=BG_CARD_LIGHT, corner_radius=6, padx=8, pady=6)
        self.lbl_guide.pack(fill="x", pady=(0, 6))

        self.btn_portal = ctk.CTkButton(body, text="🔗 Open Security Portal", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"), fg_color=BORDER_GLOW, hover_color="#0284c7", height=26, command=self._open_portal)
        self.btn_portal.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(body, text="Email Address:", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"), text_color="#cbd5e1").pack(anchor="w")
        self.ent_user = ctk.CTkEntry(body, placeholder_text="yourname@gmail.com", fg_color=BG_CARD, border_color=BORDER_CYBER, height=30)
        self.ent_user.pack(fill="x", pady=(2, 6))

        ctk.CTkLabel(body, text="App Password (16 characters):", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"), text_color="#cbd5e1").pack(anchor="w")
        pwd_box = ctk.CTkFrame(body, fg_color="transparent")
        pwd_box.pack(fill="x", pady=(2, 6))
        self.ent_pwd = ctk.CTkEntry(pwd_box, placeholder_text="16-character App Password", show="*", fg_color=BG_CARD, border_color=BORDER_CYBER, height=30)
        self.ent_pwd.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.btn_eye = ctk.CTkButton(pwd_box, text="👁", width=34, height=30, fg_color=BG_CARD, border_color=BORDER_CYBER, border_width=1, command=self._toggle_pwd)
        self.btn_eye.pack(side="right")

        self.lbl_status = ctk.CTkLabel(body, text="Ready.", font=ctk.CTkFont(family="Segoe UI", size=10), text_color=TEXT_MUTED, wraplength=460, justify="left")
        self.lbl_status.pack(fill="x", pady=(4, 6))

        btn_box = ctk.CTkFrame(self, fg_color=BG_CARD, height=48)
        btn_box.pack(fill="x", side="bottom")
        self.btn_test = ctk.CTkButton(btn_box, text="🧪 Test Connection", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"), fg_color="#1e293b", hover_color="#334155", border_color=BORDER_CYBER, border_width=1, command=self._start_test, height=30, width=130)
        self.btn_test.pack(side="left", padx=12, pady=8)

        ctk.CTkButton(btn_box, text="💾 Save", font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"), fg_color="#10b981", hover_color="#059669", command=self._save_credentials, height=30, width=110).pack(side="right", padx=12, pady=8)

    def _on_provider_changed(self, choice: str) -> None:
        p = PROVIDER_PRESETS.get(choice, PROVIDER_PRESETS["Gmail (Recommended)"])
        self.lbl_guide.configure(text=p["instructions"])
        self.btn_portal.configure(state="normal" if p["portal_url"] else "disabled")

    def _open_portal(self) -> None:
        p = PROVIDER_PRESETS.get(self.cmb_provider.get(), {})
        open_portal(p.get("portal_url", ""))

    def _toggle_pwd(self) -> None:
        self.ent_pwd.configure(show="" if self.ent_pwd.cget("show") == "*" else "*")

    def _load_current_values(self) -> None:
        self.cmb_provider.set("Gmail (Recommended)")
        self._on_provider_changed("Gmail (Recommended)")
        self.ent_user.insert(0, self._current_settings.get("email_user", ""))
        self.ent_pwd.insert(0, self._current_settings.get("email_password", ""))

    def _start_test(self) -> None:
        self.lbl_status.configure(text="⏳ Connecting to mail server...", text_color=ACCENT_CYAN)
        self.btn_test.configure(state="disabled")
        threading.Thread(target=self._run_verification, daemon=True).start()

    def _run_verification(self) -> None:
        p = PROVIDER_PRESETS.get(self.cmb_provider.get(), PROVIDER_PRESETS["Gmail (Recommended)"])
        cfg = {"email_user": self.ent_user.get().strip(), "email_password": self.ent_pwd.get().strip(), "email_imap_server": p.get("imap_server", "imap.gmail.com"), "email_smtp_server": p.get("smtp_server", "smtp.gmail.com"), "email_smtp_port": p.get("smtp_port", 587)}
        ok, msg = test_full_email_configuration(cfg)
        self.after(0, lambda: self._update_test_result(ok, msg))

    def _update_test_result(self, ok: bool, msg: str) -> None:
        self.lbl_status.configure(text=msg, text_color="#10b981" if ok else "#f43f5e")
        self.btn_test.configure(state="normal")

    def _save_credentials(self) -> None:
        p = PROVIDER_PRESETS.get(self.cmb_provider.get(), PROVIDER_PRESETS["Gmail (Recommended)"])
        payload = {"email_user": self.ent_user.get().strip(), "email_password": self.ent_pwd.get().strip(), "email_imap_server": p.get("imap_server", "imap.gmail.com"), "email_smtp_server": p.get("smtp_server", "smtp.gmail.com"), "email_smtp_port": p.get("smtp_port", 587)}
        if save_email_settings(payload):
            self.lbl_status.configure(text="✅ Credentials saved successfully!", text_color="#10b981")
            if self.on_saved:
                self.on_saved()
            self.after(500, self.destroy)
        else:
            self.lbl_status.configure(text="❌ Failed to save credentials", text_color="#f43f5e")
