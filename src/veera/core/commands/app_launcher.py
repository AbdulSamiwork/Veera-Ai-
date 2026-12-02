"""
Application and Folder Lifecycle Launcher.

Provides execution, termination, and folder shortcuts for registered desktop targets.
"""

from __future__ import annotations

import logging
import os
import subprocess
import webbrowser

import psutil

logger = logging.getLogger("veera.core.commands.app_launcher")

USER_HOME = os.path.expanduser("~")

# Canonical app key -> (display name, executable path, process name)
APP_REGISTRY: dict[str, dict] = {
    "chrome": {
        "display": "Google Chrome",
        "path": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "process": "chrome.exe",
    },
    "notepad": {
        "display": "Notepad",
        "path": "notepad.exe",
        "process": "notepad.exe",
    },
    "calculator": {
        "display": "Calculator",
        "path": "calc.exe",
        "process": "Calculator.exe",
    },
    "vscode": {
        "display": "Visual Studio Code",
        "path": "code",
        "process": "Code.exe",
    },
    "explorer": {
        "display": "File Explorer",
        "path": "explorer.exe",
        "process": "explorer.exe",
    },
    "cmd": {
        "display": "Command Prompt",
        "path": "cmd.exe",
        "process": "cmd.exe",
    },
    "paint": {
        "display": "Microsoft Paint",
        "path": "mspaint.exe",
        "process": "mspaint.exe",
    },
    "word": {
        "display": "Microsoft Word",
        "path": r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
        "process": "WINWORD.EXE",
    },
    "excel": {
        "display": "Microsoft Excel",
        "path": r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",
        "process": "EXCEL.EXE",
    },
    "youtube": {
        "display": "YouTube",
        "url": "https://www.youtube.com",
    },
}

FOLDER_REGISTRY: dict[str, str] = {
    "downloads": os.path.join(USER_HOME, "Downloads"),
    "documents": os.path.join(USER_HOME, "Documents"),
    "desktop": os.path.join(USER_HOME, "Desktop"),
    "pictures": os.path.join(USER_HOME, "Pictures"),
    "videos": os.path.join(USER_HOME, "Videos"),
    "music": os.path.join(USER_HOME, "Music"),
    "onedrive": os.path.join(USER_HOME, "OneDrive"),
}


def open_app(canonical: str) -> str:
    """Launch a registered application. Returns a status message."""
    info = APP_REGISTRY.get(canonical)
    if not info:
        return f"Sorry, I don't know how to open '{canonical}'."

    if "url" in info:
        webbrowser.open(info["url"])
        return f"Opening {info['display']} for you, Boss."

    try:
        subprocess.Popen(
            info["path"],
            shell=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return f"Opening {info['display']} for you."
    except FileNotFoundError:
        return f"Could not find {info['display']} at the expected path. Please check the installation."
    except Exception as exc:
        return f"Failed to open {info['display']}: {exc}"


def close_app(canonical: str) -> str:
    """Terminate a registered application by process name. Returns a status message."""
    info = APP_REGISTRY.get(canonical)
    if not info:
        return f"Sorry, I don't know how to close '{canonical}'."

    proc_name = info["process"]
    killed = False

    for proc in psutil.process_iter(attrs=["name"]):
        try:
            if proc.info["name"] and proc.info["name"].lower() == proc_name.lower():
                proc.terminate()
                killed = True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    if killed:
        return f"Closed {info['display']}."
    return f"{info['display']} doesn't seem to be running."


def open_folder(canonical: str) -> str:
    """Open a system folder in File Explorer. Returns a status message."""
    path = FOLDER_REGISTRY.get(canonical)
    if not path:
        return f"Sorry, I don't have a shortcut for folder '{canonical}'."

    if not os.path.isdir(path):
        return f"The folder '{path}' does not exist on this system."

    os.startfile(path)
    return f"Opening {canonical.title()} folder."


def web_search(query: str) -> str:
    """Open a Google search for query in the default browser."""
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    webbrowser.open(url)
    return f"Searching Google for '{query}'."
