"""
PC Maintenance, Cache Eviction, and Downloads Sorting Engine.
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
from typing import Dict, List

import psutil

logger = logging.getLogger("veera.agents.pc.cleaner")
USER_HOME: str = os.path.expanduser("~")

FILE_CATEGORIES: Dict[str, List[str]] = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico", ".tiff"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"],
    "Music": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"],
    "Documents": [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".csv", ".rtf"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".go", ".rs", ".ts", ".json", ".xml", ".yml", ".yaml"],
    "Installers": [".exe", ".msi", ".dmg", ".deb", ".apk"],
    "Fonts": [".ttf", ".otf", ".woff", ".woff2"],
}


def optimize_pc() -> str:
    """Executes a host optimization sequence (temp eviction, DNS cache flush, trash purge)."""
    results: List[str] = []
    freed_mb: float = 0.0

    temp_dirs = [
        os.environ.get("TEMP", os.path.join(USER_HOME, "AppData", "Local", "Temp")),
        os.path.join(os.environ.get("SYSTEMROOT", r"C:\Windows"), "Temp"),
    ]

    for temp_dir in temp_dirs:
        if not os.path.isdir(temp_dir):
            continue
        count = 0
        for item in os.listdir(temp_dir):
            item_path = os.path.join(temp_dir, item)
            try:
                if os.path.isfile(item_path):
                    size = os.path.getsize(item_path)
                    os.remove(item_path)
                    freed_mb += size / (1024 * 1024)
                    count += 1
                elif os.path.isdir(item_path):
                    size = sum(
                        os.path.getsize(os.path.join(dp, f))
                        for dp, _, fns in os.walk(item_path)
                        for f in fns
                        if os.path.exists(os.path.join(dp, f))
                    )
                    shutil.rmtree(item_path, ignore_errors=True)
                    freed_mb += size / (1024 * 1024)
                    count += 1
            except (PermissionError, OSError):
                continue
        if count > 0:
            results.append(f"Purged {count} temporary items from {os.path.basename(temp_dir)}")

    chrome_cache = os.path.join(
        USER_HOME, "AppData", "Local", "Google", "Chrome", "User Data", "Default", "Cache", "Cache_Data"
    )
    if os.path.isdir(chrome_cache):
        try:
            chrome_running = any(
                p.info.get("name") and "chrome" in str(p.info["name"]).lower()
                for p in psutil.process_iter(attrs=["name"])
            )
            if not chrome_running:
                cache_size = sum(
                    os.path.getsize(os.path.join(dp, f))
                    for dp, _, fns in os.walk(chrome_cache)
                    for f in fns
                    if os.path.exists(os.path.join(dp, f))
                )
                shutil.rmtree(chrome_cache, ignore_errors=True)
                freed_mb += cache_size / (1024 * 1024)
                results.append("Purged Google Chrome disk cache")
        except Exception as err:
            logger.debug("Chrome cache eviction skipped: %s", err)

    try:
        subprocess.run(["ipconfig", "/flushdns"], capture_output=True, timeout=10, shell=True)
        results.append("DNS resolver cache flushed")
    except Exception as err:
        logger.debug("DNS flush failed: %s", err)

    try:
        import ctypes
        ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, 0x07)
        results.append("Recycle bin emptied")
    except Exception as err:
        logger.debug("Recycle bin empty skipped: %s", err)

    summary = ", ".join(results) if results else "No reclaimable artifacts encountered"
    return f"Boss, PC maintenance sequence complete: {summary}. Reclaimed approximately {freed_mb:.0f} MB."


def organize_downloads() -> str:
    """Categorizes and moves disparate files in the Downloads directory into semantic subfolders."""
    downloads = os.path.join(USER_HOME, "Downloads")
    if not os.path.isdir(downloads):
        return "Boss, Downloads directory was not found on this system."

    moved_count = 0
    for filename in os.listdir(downloads):
        filepath = os.path.join(downloads, filename)
        if os.path.isdir(filepath):
            continue

        ext = os.path.splitext(filename)[1].lower()
        target_folder = "Other"

        for category, extensions in FILE_CATEGORIES.items():
            if ext in extensions:
                target_folder = category
                break

        dest_dir = os.path.join(downloads, target_folder)
        os.makedirs(dest_dir, exist_ok=True)

        dest_path = os.path.join(dest_dir, filename)
        if os.path.exists(dest_path):
            base, ext_part = os.path.splitext(filename)
            counter = 1
            while os.path.exists(dest_path):
                dest_path = os.path.join(dest_dir, f"{base}_{counter}{ext_part}")
                counter += 1

        try:
            shutil.move(filepath, dest_path)
            moved_count += 1
        except OSError:
            continue

    if moved_count > 0:
        return f"Boss, Downloads directory sorted successfully. Relocated {moved_count} files into categorized folders."
    return "Boss, your Downloads folder is already clean. No files required reorganization."
