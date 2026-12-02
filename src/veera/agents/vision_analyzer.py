"""
Multimodal Vision Perception - Gemini Flash Vision Visual Analysis Engine.
"""

from __future__ import annotations

import base64
import json
import logging
import os
import re
import urllib.request
from typing import Optional

from veera.agents.vision_capture import (
    capture_active_window,
    capture_screen,
    load_gemini_key,
)

logger = logging.getLogger("veera.agents.vision.analyzer")


def query_gemini_vision(image_bytes: bytes, prompt: str) -> Optional[str]:
    """Dispatches visual bitmap payload to Gemini Flash Vision models."""
    api_key = load_gemini_key()
    if not api_key:
        return None

    b64_image = base64.b64encode(image_bytes).decode("utf-8")
    system_instruction = (
        "You are Veera, a high-precision AI assistant analyzing visual screen content for Boss. "
        "Provide concise, natural spoken answers (2-4 sentences maximum) suitable for text-to-speech. "
        "Do not include markdown tags, bullet symbols, code blocks, or raw JSON. "
        "Describe what is displayed and provide immediate actionable diagnostic insights."
    )

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": f"{system_instruction}\n\nTask: {prompt}"},
                    {
                        "inline_data": {
                            "mime_type": "image/png",
                            "data": b64_image,
                        }
                    },
                ]
            }
        ],
        "generationConfig": {"temperature": 0.4, "maxOutputTokens": 600},
    }

    models = ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-flash-latest"]

    try:
        import requests
        for model in models:
            endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            try:
                resp = requests.post(endpoint, json=payload, timeout=12)
                if resp.status_code == 200:
                    candidate = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                    cleaned = re.sub(r"[*_`#~\[\]\(\)]", "", candidate)
                    return re.sub(r"\s+", " ", cleaned).strip()
            except requests.RequestException:
                continue
    except ImportError:
        pass

    for model in models:
        endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        try:
            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                endpoint,
                data=req_data,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=12) as response:
                result_json = json.loads(response.read().decode("utf-8"))
                candidate = result_json["candidates"][0]["content"]["parts"][0]["text"]
                cleaned = re.sub(r"[*_`#~\[\]\(\)]", "", candidate)
                return re.sub(r"\s+", " ", cleaned).strip()
        except Exception:
            continue

    return None


def analyze_screen(custom_prompt: str = "") -> str:
    """Captures entire desktop and performs multimodal visual scene analysis."""
    img_bytes = capture_screen()
    if not img_bytes:
        return "Boss, I couldn't capture the display surface. Verify PIL or MSS drivers."
    prompt = custom_prompt or "Describe what application is actively open and what information is visible."
    result = query_gemini_vision(img_bytes, prompt)
    if result:
        return f"Boss, here is what I observe: {result}"
    return "Boss, screen captured successfully, but vision analysis failed. Check your Gemini API key."


def analyze_active_window(custom_prompt: str = "") -> str:
    """Captures currently focused window and analyzes contents."""
    img_bytes = capture_active_window()
    if not img_bytes:
        return "Boss, I couldn't isolate the foreground window."
    prompt = custom_prompt or "Describe what information is displayed in this specific application window."
    result = query_gemini_vision(img_bytes, prompt)
    if result:
        return f"Boss, in the active window I observe: {result}"
    return "Boss, foreground capture succeeded but analysis timed out. Verify your API configuration."


def debug_screen_error() -> str:
    """Analyzes visual display for stack traces, error dialogs, and terminal exceptions."""
    img_bytes = capture_screen()
    if not img_bytes:
        return "Boss, unable to capture display surface for debugging."
    prompt = (
        "Inspect this screen carefully for any active stack traces, compiler errors, exceptions, "
        "or warning popups across code editors, terminals, or debuggers. "
        "Explain the underlying fault and recommend an immediate fix. "
        "If no faults are apparent, state that the screen appears clear."
    )
    result = query_gemini_vision(img_bytes, prompt)
    if result:
        return result
    return "Boss, display captured but fault diagnosis encountered an API error."


def read_screen_document() -> str:
    """Performs visual OCR and summarization over on-screen documents, invoices, or graphs."""
    img_bytes = capture_screen()
    if not img_bytes:
        return "Boss, unable to capture screen for document parsing."
    prompt = (
        "Read and extract all primary text, tables, or numeric figures from this display. "
        "If it is a document, synthesize its core takeaway. "
        "If it displays a diagram or chart, report key metrics and trajectories."
    )
    result = query_gemini_vision(img_bytes, prompt)
    if result:
        return result
    return "Boss, screen capture succeeded but document extraction was unable to complete."


def analyze_image_file(filepath: str, custom_prompt: str = "") -> str:
    """Loads and inspects an image file from local filesystem."""
    sanitized_path = filepath.strip().strip('"').strip("'")
    if not os.path.isfile(sanitized_path):
        return f"Boss, target image file does not exist: {sanitized_path}"
    try:
        with open(sanitized_path, "rb") as file:
            img_bytes = file.read()
    except OSError as err:
        return f"Boss, could not open image file: {err}"
    prompt = custom_prompt or "Provide a comprehensive, concise description of this image."
    result = query_gemini_vision(img_bytes, prompt)
    if result:
        return result
    return "Boss, image loaded but multimodal analysis failed. Check your API configuration."
