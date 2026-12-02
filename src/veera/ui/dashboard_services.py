"""
Dashboard Service Attachment, Dialog Dispatchers, and Asset Initialization Helpers.
"""

from __future__ import annotations

import os
import queue
from typing import Any, Callable, Optional
import customtkinter as ctk
from PIL import Image

from veera.utils.paths import get_asset_path


def load_window_icon(window: ctk.CTk) -> Optional[ctk.CTkImage]:
    """Applies window icon and generates header logo image."""
    ico, png = get_asset_path("veera_logo.ico"), get_asset_path("veera_logo.png")
    if os.path.isfile(ico):
        try: window.iconbitmap(ico)
        except Exception: pass
    if os.path.isfile(png):
        try:
            img = Image.open(png).resize((36, 36), Image.Resampling.LANCZOS)
            return ctk.CTkImage(light_image=img, dark_image=img, size=(36, 36))
        except Exception: pass
    return None


def attach_services(ui_queue: queue.Queue, log_fn: Callable[[str, str], None]) -> None:
    """Connects Scheduler and Sentinel callbacks to dashboard UI queue."""
    try:
        from veera.services.scheduler import get_scheduler
        get_scheduler().event_callback = lambda ev, m: ui_queue.put((log_fn, (f"{ev.upper()}", f"⚡ {m}")))
    except Exception: pass

    try:
        from veera.services.sentinel import get_sentinel
        sentinel = get_sentinel()
        sentinel.register_callback(lambda ev, m: ui_queue.put((log_fn, ("SENTINEL", f"🛡️ {m}"))))
        sentinel.start()
    except Exception: pass


def open_api_dialog(parent: Any, log_fn: Callable[[str, str], None]) -> None:
    """Launches the dynamic API credentials modal."""
    from veera.ui.api_settings_dialog import ApiSettingsDialog
    ApiSettingsDialog(parent, on_saved=lambda m: log_fn("SYSTEM", f"⚡ {m}"))


def open_email_dialog(parent: Any, log_fn: Callable[[str, str], None]) -> None:
    """Launches the dynamic Email settings modal."""
    from veera.ui.email_settings_dialog import EmailSettingsDialog
    EmailSettingsDialog(parent, on_saved=lambda: log_fn("SYSTEM", "⚡ Email Credentials Updated."))


def open_command_palette(parent: Any, on_select: Callable[[str], None]) -> None:
    """Launches the keyboard command palette."""
    from veera.ui.command_palette import CommandPalette
    CommandPalette(parent, on_select_cmd=on_select)


def open_welcome_dialog(parent: Any, log_fn: Callable[[str, str], None]) -> None:
    """Launches the welcome, usage guide, and API setup dialog."""
    from veera.ui.welcome_dialog import WelcomeGuideDialog
    WelcomeGuideDialog(
        parent,
        on_open_api=lambda: open_api_dialog(parent, log_fn),
        on_open_email=lambda: open_email_dialog(parent, log_fn),
    )


def check_special_dialogs(
    cmd: str,
    parent: Any,
    log_fn: Callable[[str, str], None],
    on_select: Callable[[str], None],
) -> bool:
    """Intercepts settings dialog requests from text input or action buttons."""
    c = cmd.lower()
    if "api" in c and any(w in c for w in ("setting", "key", "config", "open")):
        open_api_dialog(parent, log_fn)
        log_fn("SYSTEM", "⚡ Opening AI API Configuration Dialog...")
        return True
    if "email" in c and any(w in c for w in ("setting", "config", "setup", "password", "open")):
        open_email_dialog(parent, log_fn)
        log_fn("SYSTEM", "⚡ Opening Email Configuration Dialog...")
        return True
    if c.strip() in ("help", "guide", "tutorial", "welcome", "intro", "setup guide"):
        open_welcome_dialog(parent, log_fn)
        log_fn("SYSTEM", "📖 Opening Welcome & Setup Guide...")
        return True
    if "palette" in c or ("command" in c and "open" in c):
        open_command_palette(parent, on_select)
        return True
    return False
