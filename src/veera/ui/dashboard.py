"""
Cyberpunk HUD Dashboard Application Window with System Tray & Siri Glow Overlay.

Coordinates visualization, audio interaction, conversation streams, action execution,
system tray background persistence, command palette, and Siri-style floating glowing orb overlay.
"""

from __future__ import annotations

import logging
import queue
import threading
import warnings
from datetime import datetime
from typing import Optional
import customtkinter as ctk

warnings.filterwarnings("ignore", category=UserWarning)

from veera.ui.canvas import (
    BG_DARK, BG_CARD, BORDER_CYBER, ACCENT_CYAN, ACCENT_AMBER, ACCENT_BLUE, ACCENT_GREEN,
)
from veera.ui.components import (
    HeaderComponent, CorePanelComponent, ChatFeedComponent, InputBarComponent, FooterComponent,
)
from veera.ui.dashboard_services import (
    attach_services, check_special_dialogs, load_window_icon,
    open_api_dialog, open_command_palette, open_email_dialog, open_welcome_dialog,
)
from veera.ui.siri_overlay import SiriGlowOverlay
from veera.ui.theme_manager import THEMES, get_active_palette, get_active_theme_name, set_active_theme_name
from veera.ui.tray_manager import TrayIconManager
from veera.ui.visualizer_canvas import AudioWaveVisualizer
from veera.ui.voice_worker import VoiceWorker

STATUS_PALETTE = {
    "STANDBY": (ACCENT_CYAN, "#091c36", "● STANDBY"),
    "LISTENING": (ACCENT_AMBER, "#422006", "🎙️ LISTENING..."),
    "PROCESSING": (ACCENT_BLUE, "#1e1b4b", "🧠 SYNTHESIZING..."),
    "SPEAKING": (ACCENT_GREEN, "#022c22", "🔊 TRANSMITTING..."),
}


class FridayDashboard(ctk.CTk):
    """Main CustomTkinter application window representing the Veera HUD."""

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")
        self.title("VEERA // NEURAL HUD OS v2.5")
        self.geometry("1120x760")
        self.minsize(980, 680)
        self.configure(fg_color=BG_DARK)

        self.logo_image = load_window_icon(self)
        self.is_running: bool = True
        self.ui_queue: queue.Queue = queue.Queue()
        self.after(30, self._process_ui_queue)

        self._assemble_ui_components()
        self._init_tray_daemon()
        self.siri = SiriGlowOverlay(self, on_expand_full=self._restore_from_background)

        self.voice_worker = VoiceWorker(
            set_status=self.set_status,
            log_message=self.log_message,
            is_running=lambda: self.is_running,
            on_wake=lambda: self.ui_queue.put((self._on_voice_wake, ())),
        )
        self.voice_worker.start()
        self.protocol("WM_DELETE_WINDOW", self._on_minimize_to_tray)
        for k in ("<Control-k>", "<Control-K>"):
            self.bind(k, lambda e: open_command_palette(self, self._on_cmd_submitted))
        self.after(1000, self._telemetry_tick)
        self._apply_full_theme()
        attach_services(self.ui_queue, self.log_message)
        self.after(600, self._check_first_run_guide)

    def _assemble_ui_components(self) -> None:
        self.header = HeaderComponent(
            self, self.logo_image,
            on_toggle_pin=lambda v: self.attributes("-topmost", v),
            on_open_api_settings=lambda: open_api_dialog(self, self.log_message),
            on_open_email_settings=lambda: open_email_dialog(self, self.log_message),
            on_open_palette=lambda: open_command_palette(self, self._on_cmd_submitted),
            on_cycle_theme=self._cycle_theme,
            on_open_guide=lambda: open_welcome_dialog(self, self.log_message),
        )
        self.header.pack(fill="x")

        box = ctk.CTkFrame(self, fg_color="transparent"); box.pack(fill="both", expand=True, padx=16, pady=6)
        self.core_panel = CorePanelComponent(box, on_wake_click=lambda: self.voice_worker.trigger_manual_listen(), on_protocol_cmd=self._execute_silent_cmd)
        self.core_panel.pack(side="left", fill="y", padx=(0, 10))

        self.right_panel = ctk.CTkFrame(box, fg_color=BG_CARD, corner_radius=18, border_width=1, border_color=BORDER_CYBER)
        self.right_panel.pack(side="right", fill="both", expand=True)

        self.chat_feed = ChatFeedComponent(self.right_panel); self.chat_feed.pack(fill="both", expand=True)
        self.wave_visualizer = AudioWaveVisualizer(self.right_panel, height=36); self.wave_visualizer.pack(fill="x", padx=18, pady=(0, 4))
        self.input_bar = InputBarComponent(self.right_panel, on_submit=self._on_cmd_submitted, on_chip_click=self._execute_silent_cmd); self.input_bar.pack(fill="x")
        self.footer = FooterComponent(self); self.footer.pack(fill="x", side="bottom")

        self.log_message("SYSTEM", f"Veera Neural Core v2.5 initialized at {datetime.now().strftime('%H:%M:%S')}")
        self.log_message("FRIDAY", "Online and synchronized, Boss. Ready for instructions.")

    def _init_tray_daemon(self) -> None:
        self.tray = TrayIconManager(
            on_restore=lambda: self.ui_queue.put((self._restore_from_background, ())),
            on_email_check=lambda: self.voice_worker.process_command("kitni unread emails hain"),
            on_open_api=lambda: self.ui_queue.put((open_api_dialog, (self, self.log_message))),
            on_open_email=lambda: self.ui_queue.put((open_email_dialog, (self, self.log_message))),
            on_quit=lambda: self.ui_queue.put((self._quit_application, ())),
        )
        self.tray.start()

    def _process_ui_queue(self) -> None:
        try:
            while not self.ui_queue.empty(): cb, args = self.ui_queue.get_nowait(); cb(*args)
        except Exception: pass
        if self.is_running: self.after(30, self._process_ui_queue)

    def _telemetry_tick(self) -> None:
        if self.is_running: self.footer.update_metrics(); self.after(2000, self._telemetry_tick)

    def set_status(self, state: str, detail_text: str = "") -> None:
        self.ui_queue.put((self._apply_status, (state, detail_text)))

    def _apply_status(self, state: str, detail_text: str = "") -> None:
        fg, bg, label = STATUS_PALETTE.get(state, (ACCENT_CYAN, "#091c36", f"● {state}"))
        self.header.update_status(label, fg, bg)
        self.core_panel.set_core_state(state, detail_text)
        self.wave_visualizer.set_state(state)
        if hasattr(self, "siri"): self.siri.update_status(state, detail_text)

    def _on_voice_wake(self) -> None:
        """Summons Siri glowing orb overlay when sleeping in background, or restores HUD."""
        if self.state() == "withdrawn" or self.state() == "iconic":
            self.siri.show_awake(state="LISTENING", text="Listening for command...")
        else:
            self._restore_from_background()

    def _trigger_wake_aura(self) -> None:
        """Fires iridescent Apple-style wake halo across Arc Core and waveform."""
        if hasattr(self, "core_panel"): self.core_panel.canvas_core.trigger_aura_glow()
        if hasattr(self, "wave_visualizer"): self.wave_visualizer.trigger_aura()

    def _apply_full_theme(self) -> None:
        """Applies active palette colors across all dashboard HUD components."""
        p = get_active_palette()
        self.configure(fg_color=p["bg_dark"])
        if hasattr(self, "header"): self.header.apply_theme_palette(p)
        if hasattr(self, "core_panel"): self.core_panel.apply_theme_palette(p)
        if hasattr(self, "wave_visualizer"): self.wave_visualizer.set_theme_colors(p["accent"], p["bg_card_light"])
        if hasattr(self, "right_panel"): self.right_panel.configure(fg_color=p["bg_card"], border_color=p["border_cyber"])

    def _cycle_theme(self) -> None:
        names = list(THEMES.keys())
        nxt = names[(names.index(get_active_theme_name()) + 1) % len(names)]
        set_active_theme_name(nxt); self._apply_full_theme()
        self.log_message("SYSTEM", f"🎨 Theme switched to: {nxt}")

    def log_message(self, sender: str, text: str) -> None:
        self.ui_queue.put((self.chat_feed.append_message_card, (sender, text)))
        if sender != "SYSTEM" and hasattr(self, "siri"):
            self.siri.update_status("SPEAKING" if sender == "FRIDAY" else "PROCESSING", text)

    def _dispatch_text(self, cmd: str, prefix: str = "") -> None:
        if check_special_dialogs(cmd, self, self.log_message, self._on_cmd_submitted): return
        self.log_message("BOSS", f"{prefix}{cmd}")
        threading.Thread(target=self.voice_worker.process_command, args=(cmd,), daemon=True).start()

    def _on_cmd_submitted(self, cmd: str) -> None: self._dispatch_text(cmd)
    def _execute_silent_cmd(self, cmd: str) -> None: self._dispatch_text(cmd, prefix="[Protocol] ")

    def _check_first_run_guide(self) -> None:
        """Displays the welcome & setup guide popup on first launch after installation."""
        try:
            from veera.ui.welcome_dialog import is_onboarding_completed
            if not is_onboarding_completed():
                open_welcome_dialog(self, self.log_message)
        except Exception:
            pass

    def _on_minimize_to_tray(self) -> None:
        self.withdraw()
        self.tray.show_notification("Veera AI Assistant", "Running in background standby. Say 'Friday' or double-click to restore.")

    def _restore_from_background(self) -> None:
        if hasattr(self, "siri"): self.siri.withdraw()
        self.deiconify(); self.state("normal"); self.lift()
        self.attributes("-topmost", True); self.attributes("-topmost", False); self.focus_force()
        self._trigger_wake_aura()

    def _quit_application(self) -> None:
        self.is_running = False
        self.tray.stop()
        self.wave_visualizer.stop()
        if hasattr(self, "siri"): self.siri.orb.stop(); self.siri.destroy()
        self.destroy()


def launch_gui() -> None:
    """Instantiates and opens the Friday Cyberpunk HUD Dashboard."""
    app = FridayDashboard()
    app.mainloop()
