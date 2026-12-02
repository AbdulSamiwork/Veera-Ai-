"""
Natural Language Intent and Wake-Word Parser.

Normalizes voice inputs, extracts wake-word tokens, and detects session control intents.
"""

from __future__ import annotations

import re

OPEN_VERBS: set[str] = {
    "open", "launch", "start", "run", "chalu", "kholo", "khol",
    "shuru", "chalao", "on karo", "kholna", "kholain",
}
CLOSE_VERBS: set[str] = {
    "close", "quit", "exit", "kill", "stop", "shut",
    "band", "band karo", "band kardo", "hatao", "hatana",
    "bnd karo", "bnd kro",
}
SEARCH_VERBS: set[str] = {
    "search", "google", "find", "look up", "lookup",
    "talaash", "dhundo", "dhoondo", "search karo", "search kro",
}

APP_ALIASES: dict[str, str] = {
    "chrome": "chrome", "google chrome": "chrome", "google": "chrome", "browser": "chrome", "krom": "chrome",
    "notepad": "notepad", "note pad": "notepad", "notes": "notepad", "notpad": "notepad",
    "calculator": "calculator", "calc": "calculator", "calci": "calculator", "hisaab": "calculator",
    "vscode": "vscode", "vs code": "vscode", "visual studio code": "vscode", "code": "vscode",
    "explorer": "explorer", "file explorer": "explorer", "file manager": "explorer", "files": "explorer",
    "cmd": "cmd", "command prompt": "cmd", "terminal": "cmd", "command line": "cmd",
    "paint": "paint", "ms paint": "paint", "microsoft paint": "paint",
    "word": "word", "ms word": "word", "microsoft word": "word",
    "excel": "excel", "ms excel": "excel", "microsoft excel": "excel",
    "youtube": "youtube", "you tube": "youtube", "utube": "youtube", "yt": "youtube",
    "یوتوب": "youtube", "یوٹیوب": "youtube", "یو ٹیوب": "youtube",
}

FOLDER_ALIASES: dict[str, str] = {
    "downloads": "downloads", "download": "downloads",
    "documents": "documents", "document": "documents", "docs": "documents",
    "desktop": "desktop",
    "pictures": "pictures", "photos": "pictures", "tasveerain": "pictures",
    "videos": "videos", "video": "videos",
    "music": "music", "songs": "music", "gaane": "music",
    "onedrive": "onedrive", "one drive": "onedrive",
}

EXIT_PATTERNS = [
    r"\b(?:exit friday|quit friday|close friday|shutdown friday|friday band ho jao|friday exit|friday quit|friday close)\b",
    r"^(?:exit|quit|terminate)$",
]

SLEEP_PATTERNS = [
    r"\b(?:go to sleep|sleep now|enter standby|standby mode|chup ho jao|araam karo|shukriya|thank you|thanks friday|thanks veera|bas friday|bas veera|stop listening)\b",
    r"^(?:sleep|standby|so jao|silent|chup|bas|bye|good night|thanks|thank you|shukriya)$",
]

WAKE_WORDS: list[str] = [
    "hey friday", "hello friday", "suno friday", "sun friday", "oye friday", "hi friday",
    "hey fryday", "hello fryday", "suno fryday", "sun fryday", "oye fryday", "hi fryday",
    "hey fridays", "hello fridays", "ok friday", "okay friday",
    "haan friday", "acha friday", "achha friday", "accha friday",
    "friday suno", "friday bolo", "friday ji",
    "ہیلو فرائیڈے", "سنو فرائیڈے", "اوئے فرائیڈے", "ہائے فرائیڈے",
    "ہیلو ویرا", "سنو ویرا", "اوئے ویرا", "ہائے ویرا",
    "friday", "fridays", "fryday", "frydays", "fry day", "fried day",
    "freeday", "fraiday", "fariday", "frieday", "fraidey", "fraidy",
    "frida", "fridee", "fride", "fridi",
    "فرائیڈے", "فرائی ڈے", "جمعہ",
    "hey veera", "hello veera", "suno veera", "sun veera", "oye veera", "hi veera",
    "hey vera", "hello vera", "suno vera", "sun vera", "oye vera", "hi vera",
    "ok veera", "okay veera",
    "haan veera", "acha veera", "veera suno", "veera bolo", "veera ji",
    "veera", "vera", "weera", "vira", "veeras", "viraa",
    "ویرا", "ویراہ",
]

STANDALONE_WAKE_TERMS = {
    "friday", "fridays", "fryday", "frydays", "freeday", "fraiday", "fariday", "frieday",
    "fraidey", "fraidy", "frida", "fridee", "fride", "fridi",
    "فرائیڈے", "فرائی ڈے", "جمعہ",
    "veera", "vera", "weera", "vira", "veeras", "viraa",
    "ویرا", "ویراہ",
}

WAKE_FILLER_TERMS = {
    "suno", "sun", "bolo", "bhai", "ji", "oye", "aye", "aey", "arey",
    "haan", "han", "acha", "achha", "accha", "ok", "okay", "so", "o", "oh",
    "please", "zara", "batao", "kaho",
    "سنو", "بولو", "جی", "اوئے", "ہاں", "اچھا",
}


def _normalise(text: str) -> str:
    """Strip extra whitespace and punctuation noise."""
    text = re.sub(r"[^\w\s]", "", text)
    return " ".join(text.lower().split())


def _find_verb_and_target(text: str) -> tuple[str, str, str] | None:
    """Attempt to extract (action, target_key, canonical_key) from text."""
    norm = _normalise(text)

    for verb in sorted(SEARCH_VERBS, key=len, reverse=True):
        if verb in norm:
            query = norm.split(verb, 1)[-1].strip()
            if query:
                return ("search", query, query)

    action = None
    for verb in sorted(CLOSE_VERBS, key=len, reverse=True):
        if verb in norm:
            action = "close"
            norm = norm.replace(verb, "", 1).strip()
            break
    if action is None:
        for verb in sorted(OPEN_VERBS, key=len, reverse=True):
            if verb in norm:
                action = "open"
                norm = norm.replace(verb, "", 1).strip()
                break

    if action is None:
        for alias in sorted(APP_ALIASES, key=len, reverse=True):
            if norm == alias:
                return ("open", alias, APP_ALIASES[alias])
        return None

    remaining = norm.strip()
    for alias in sorted(APP_ALIASES, key=len, reverse=True):
        if alias in remaining:
            return (action, alias, APP_ALIASES[alias])

    for alias in sorted(FOLDER_ALIASES, key=len, reverse=True):
        if alias in remaining:
            return (action, alias, FOLDER_ALIASES[alias])

    return None


def extract_wake_word(text: str) -> tuple[bool, str]:
    """Check if text contains any wake word trigger."""
    norm = _normalise(text)
    if not norm:
        return False, ""

    tokens = norm.split()
    non_filler_tokens = [t for t in tokens if t not in WAKE_FILLER_TERMS]
    if len(non_filler_tokens) == 1 and non_filler_tokens[0] in STANDALONE_WAKE_TERMS:
        return True, ""

    for trigger in sorted(WAKE_WORDS, key=len, reverse=True):
        pattern = r"(?:^|\s)" + re.escape(trigger) + r"(?:\s|$)"
        if re.search(pattern, norm):
            remaining = re.sub(pattern, " ", norm, count=1).strip()
            clean_tokens = [t for t in remaining.split() if t]
            while clean_tokens and clean_tokens[0] in WAKE_FILLER_TERMS:
                clean_tokens.pop(0)
            while clean_tokens and clean_tokens[-1] in WAKE_FILLER_TERMS:
                clean_tokens.pop()
            return True, " ".join(clean_tokens).strip()

    if tokens:
        first_idx = -1
        for i, t in enumerate(tokens[:3]):
            if t in STANDALONE_WAKE_TERMS:
                first_idx = i
                break
        if first_idx != -1:
            remaining_tokens = tokens[first_idx + 1:]
            while remaining_tokens and remaining_tokens[0] in WAKE_FILLER_TERMS:
                remaining_tokens.pop(0)
            return True, " ".join(remaining_tokens).strip()

    return False, norm


def is_sleep_command(text: str) -> bool:
    """Return True if user explicitly asks Friday to go to sleep / standby."""
    norm = _normalise(text)
    if any(w in norm for w in ("restart", "reset", "reboot")):
        return False
    return any(re.search(pat, norm) for pat in SLEEP_PATTERNS)


def is_exit_command(text: str) -> bool:
    """Return True only if user explicitly wants to terminate the assistant application."""
    norm = _normalise(text)
    if any(w in norm for w in ("music", "song", "video", "media", "timer", "laptop", "pc")):
        return False
    return any(re.search(pat, norm) for pat in EXIT_PATTERNS)
