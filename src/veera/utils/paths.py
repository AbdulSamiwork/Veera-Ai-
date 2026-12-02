"""
Path Resolution and Environment Configuration Utilities.

Provides a centralized, deterministic mechanism for resolving filesystem paths
across the project lifecycle (configuration files, runtime state, assets,
plugins, and root-level artifacts).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

IS_FROZEN: bool = getattr(sys, "frozen", False)


def _resolve_project_root() -> Path:
    """Locates canonical project root or runtime extraction dir."""
    if IS_FROZEN:
        if hasattr(sys, "_MEIPASS"):
            return Path(sys._MEIPASS)
        return Path(sys.executable).parent

    current = Path(__file__).resolve().parent
    for candidate in [current, current.parent, current.parent.parent, current.parent.parent.parent]:
        if (candidate / "main.py").is_file() and (candidate / "assets").is_dir():
            return candidate
    return Path(__file__).resolve().parent.parent.parent.parent


def _resolve_user_data_dir() -> Path:
    """Returns writable per-user data directory under %APPDATA% or home."""
    if IS_FROZEN:
        base = Path(os.environ.get("APPDATA", str(Path.home() / ".config")))
        target = base / "Veera"
        target.mkdir(parents=True, exist_ok=True)
        return target
    return PROJECT_ROOT


PROJECT_ROOT: Path = _resolve_project_root()
USER_DATA_DIR: Path = _resolve_user_data_dir()

SRC_DIR: Path = PROJECT_ROOT / "src"
CONFIG_DIR: Path = USER_DATA_DIR / "config" if IS_FROZEN else PROJECT_ROOT / "config"
ASSETS_DIR: Path = (
    Path(sys._MEIPASS) / "assets"
    if (IS_FROZEN and hasattr(sys, "_MEIPASS"))
    else PROJECT_ROOT / "assets"
)
PLUGINS_DIR: Path = USER_DATA_DIR / "plugins" if IS_FROZEN else PROJECT_ROOT / "plugins"

# Ensure directories exist
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
PLUGINS_DIR.mkdir(parents=True, exist_ok=True)

# Ensure search paths
for search_path in (str(PROJECT_ROOT), str(SRC_DIR)):
    if search_path not in sys.path:
        sys.path.insert(0, search_path)

DEFAULT_CONFIG_TEMPLATE = {
    "llm_provider": "auto",
    "gemini_api_key": "",
    "groq_api_key": "",
    "ollama_url": "http://localhost:11434",
    "ollama_model": "llama3",
    "max_response_sentences": 2,
    "memory_enabled": True,
    "max_history": 20,
    "persistent_memory": True,
    "tts_engine": "edge-tts",
    "voice": "en-US-AriaNeural",
    "speech_rate": "+0%",
    "email_user": "",
    "email_password": "",
    "email_imap_server": "imap.gmail.com",
    "email_smtp_server": "smtp.gmail.com",
    "email_smtp_port": 587,
    "onboarding_completed": False,
}


def _seed_missing_config(target: Path, filename: str) -> None:
    """Seeds empty/default user data files if they do not exist."""
    if filename == "config.json":
        with open(target, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_CONFIG_TEMPLATE, f, indent=2)
    elif filename in ("memory.json", "contacts.json", "routines.json"):
        with open(target, "w", encoding="utf-8") as f:
            f.write("{}\n")
    elif filename == "tasks.json":
        with open(target, "w", encoding="utf-8") as f:
            f.write("[]\n")


def get_config_path(filename: str) -> str:
    """Resolves absolute path to a config or state JSON file."""
    config_file = CONFIG_DIR / filename
    if config_file.is_file():
        return str(config_file)

    if not IS_FROZEN:
        root_file = PROJECT_ROOT / filename
        if root_file.is_file():
            return str(root_file)

    if IS_FROZEN and not config_file.exists():
        _seed_missing_config(config_file, filename)

    return str(config_file)


def get_asset_path(filename: str) -> str:
    """Resolves absolute path to a static media or branding asset."""
    asset = ASSETS_DIR / filename
    if asset.is_file():
        return str(asset)
    if IS_FROZEN:
        fallback = Path(sys.executable).parent / "assets" / filename
        if fallback.is_file():
            return str(fallback)
    return str(asset)


def get_plugins_dir() -> str:
    """Returns the absolute path to the runtime plugin directory."""
    return str(PLUGINS_DIR)
