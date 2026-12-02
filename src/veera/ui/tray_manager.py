"""
Windows System Tray Integration Manager.

Provides a persistent notification-area presence using native Win32 APIs,
enabling background execution, wake-word standby, and quick context actions.
"""

from __future__ import annotations

import os
import threading
from typing import Callable, Optional
import win32api
import win32con
import win32gui

from veera.utils.paths import get_asset_path

WM_TRAY_NOTIFY = win32con.WM_USER + 20
ID_RESTORE = 1001
ID_EMAIL = 1002
ID_APIS = 1003
ID_EMAIL_CFG = 1004
ID_QUIT = 1005


class TrayIconManager:
    """Manages the Windows notification area tray icon and context menu."""

    def __init__(
        self,
        on_restore: Optional[Callable[[], None]] = None,
        on_email_check: Optional[Callable[[], None]] = None,
        on_open_api: Optional[Callable[[], None]] = None,
        on_open_email: Optional[Callable[[], None]] = None,
        on_quit: Optional[Callable[[], None]] = None,
    ) -> None:
        self.on_restore = on_restore
        self.on_email_check = on_email_check
        self.on_open_api = on_open_api
        self.on_open_email = on_open_email
        self.on_quit = on_quit

        self.hwnd: Optional[int] = None
        self._thread: Optional[threading.Thread] = None
        self._is_alive = True

    def start(self) -> None:
        """Launches the Win32 window message loop in a background thread."""
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def _run_loop(self) -> None:
        wc = win32gui.WNDCLASS()
        hinst = wc.hInstance = win32api.GetModuleHandle(None)
        wc.lpszClassName = "VeeraTrayClass"
        wc.lpfnWndProc = self._wnd_proc
        try:
            win32gui.RegisterClass(wc)
        except Exception:
            pass

        self.hwnd = win32gui.CreateWindow(
            wc.lpszClassName, "VeeraTrayWindow", 0, 0, 0, 0, 0, 0, 0, hinst, None
        )
        self._create_tray_icon()
        win32gui.PumpMessages()

    def _create_tray_icon(self) -> None:
        ico_path = get_asset_path("veera_logo.ico")
        hicon = win32gui.LoadIcon(0, win32con.IDI_APPLICATION)
        if os.path.isfile(ico_path):
            try:
                hicon = win32gui.LoadImage(
                    0, ico_path, win32con.IMAGE_ICON, 0, 0,
                    win32con.LR_LOADFROMFILE | win32con.LR_DEFAULTSIZE
                )
            except Exception:
                pass

        flags = win32gui.NIF_ICON | win32gui.NIF_MESSAGE | win32gui.NIF_TIP
        nid = (self.hwnd, 0, flags, WM_TRAY_NOTIFY, hicon, "Veera AI Assistant")
        win32gui.Shell_NotifyIcon(win32gui.NIM_ADD, nid)

    def _show_menu(self) -> None:
        menu = win32gui.CreatePopupMenu()
        win32gui.AppendMenu(menu, win32con.MF_STRING, ID_RESTORE, "🖥️ Show Veera HUD")
        win32gui.AppendMenu(menu, win32con.MF_STRING, ID_EMAIL, "📬 Check Unread Emails")
        win32gui.AppendMenu(menu, win32con.MF_SEPARATOR, 0, "")
        win32gui.AppendMenu(menu, win32con.MF_STRING, ID_APIS, "⚙️ AI API Settings")
        win32gui.AppendMenu(menu, win32con.MF_STRING, ID_EMAIL_CFG, "📧 Email Settings")
        win32gui.AppendMenu(menu, win32con.MF_SEPARATOR, 0, "")
        win32gui.AppendMenu(menu, win32con.MF_STRING, ID_QUIT, "❌ Exit Veera")

        pos = win32gui.GetCursorPos()
        win32gui.SetForegroundWindow(self.hwnd)
        win32gui.TrackPopupMenu(menu, win32con.TPM_RIGHTBUTTON, pos[0], pos[1], 0, self.hwnd, None)
        win32gui.PostMessage(self.hwnd, win32con.WM_NULL, 0, 0)

    def _wnd_proc(self, hwnd: int, msg: int, wparam: int, lparam: int) -> int:
        if msg == WM_TRAY_NOTIFY:
            if lparam in (win32con.WM_LBUTTONDBLCLK, win32con.WM_LBUTTONUP):
                if self.on_restore:
                    self.on_restore()
            elif lparam == win32con.WM_RBUTTONUP:
                self._show_menu()
        elif msg == win32con.WM_COMMAND:
            cmd_id = win32gui.LOWORD(wparam)
            if cmd_id == ID_RESTORE and self.on_restore:
                self.on_restore()
            elif cmd_id == ID_EMAIL and self.on_email_check:
                self.on_email_check()
            elif cmd_id == ID_APIS and self.on_open_api:
                self.on_open_api()
            elif cmd_id == ID_EMAIL_CFG and self.on_open_email:
                self.on_open_email()
            elif cmd_id == ID_QUIT and self.on_quit:
                self.on_quit()
        elif msg == win32con.WM_DESTROY:
            win32gui.Shell_NotifyIcon(win32gui.NIM_DELETE, (self.hwnd, 0))
            win32gui.PostQuitMessage(0)
        return win32gui.DefWindowProc(hwnd, msg, wparam, lparam)

    def show_notification(self, title: str, message: str) -> None:
        """Sends a modern balloon notification from the system tray."""
        if not self.hwnd:
            return
        try:
            nid = (
                self.hwnd, 0, win32gui.NIF_INFO, 0, 0, "",
                message, 200, title, win32gui.NIIF_INFO
            )
            win32gui.Shell_NotifyIcon(win32gui.NIM_MODIFY, nid)
        except Exception:
            pass

    def stop(self) -> None:
        """Removes the tray icon and cleans up Win32 resources."""
        if self.hwnd:
            try:
                win32gui.Shell_NotifyIcon(win32gui.NIM_DELETE, (self.hwnd, 0))
                win32gui.PostMessage(self.hwnd, win32con.WM_CLOSE, 0, 0)
            except Exception:
                pass
