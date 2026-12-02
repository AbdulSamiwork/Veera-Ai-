"""
High-Speed Speech-to-Text (STT) Transcription Engine.

Captures microphone audio frames with persistent HTTP connection pooling,
hardware stream warming, buffer flushing, and ultra-low latency pause thresholds.
"""

from __future__ import annotations

import concurrent.futures
import logging
from typing import Callable, Optional

import requests
import speech_recognition as sr
import speech_recognition.recognizers.google as sr_google

logger = logging.getLogger("veera.core.stt")

# Guarantee legacy Google speech recognizer compatibility
if not hasattr(sr.Recognizer, "recognize_google"):
    try:
        from speech_recognition.recognizers.google import recognize_legacy
        sr.Recognizer.recognize_google = recognize_legacy
    except Exception:
        pass

# Initialize high-speed pooled HTTP Keep-Alive session for Google STT
_STT_SESSION = requests.Session()
_ADAPTER = requests.adapters.HTTPAdapter(pool_connections=8, pool_maxsize=8, max_retries=1)
_STT_SESSION.mount("https://", _ADAPTER)
_STT_SESSION.mount("http://", _ADAPTER)


def _pooled_obtain_transcription(request: sr_google.Request, timeout: int = 8) -> str:
    """Dispatches audio payload using persistent HTTP session to eliminate handshake lag."""
    url = request.full_url
    data = request.data
    headers = dict(request.header_items())
    resp = _STT_SESSION.post(url, data=data, headers=headers, timeout=timeout)
    if resp.status_code != 200:
        raise sr_google.RequestError(f"Speech recognition HTTP failure: {resp.status_code}")
    return resp.text


sr_google.obtain_transcription = _pooled_obtain_transcription

_STT_EXECUTOR = concurrent.futures.ThreadPoolExecutor(max_workers=3, thread_name_prefix="VeeraSTT")


def _flush_audio_buffer(microphone: sr.Microphone) -> None:
    """Flushes stale buffered audio frames from the active hardware stream."""
    stream = getattr(microphone, "stream", None)
    if stream and hasattr(stream, "pyaudio_stream"):
        try:
            pyaudio_stream = stream.pyaudio_stream
            avail = pyaudio_stream.get_read_available()
            if avail > 0:
                pyaudio_stream.read(avail, exception_on_overflow=False)
        except Exception:
            pass


def listen(
    recognizer: sr.Recognizer,
    microphone: sr.Microphone,
    language: str = "en-IN",
    timeout: Optional[float] = 5.0,
    phrase_time_limit: Optional[float] = None,
    silent: bool = False,
    on_speaking_start: Optional[Callable[[], None]] = None,
    on_speaking_end: Optional[Callable[[], None]] = None,
) -> Optional[str]:
    """Transcribes incoming audio frames immediately once the user finishes speaking."""

    if silent:
        # ── STANDBY MODE: fixed low threshold for reliable wake-word detection ──
        recognizer.pause_threshold = 0.40
        recognizer.non_speaking_duration = 0.22
        recognizer.phrase_threshold = 0.12
        recognizer.dynamic_energy_threshold = False
        recognizer.energy_threshold = 150
        actual_limit = phrase_time_limit or 10.0
    else:
        # ── ACTIVE MODE: dynamic threshold adapts to conversation noise ──
        recognizer.pause_threshold = 0.55
        recognizer.non_speaking_duration = 0.30
        recognizer.phrase_threshold = 0.18
        recognizer.dynamic_energy_threshold = True
        recognizer.dynamic_energy_ratio = 1.5
        if recognizer.energy_threshold < 40:
            recognizer.energy_threshold = 50
        elif recognizer.energy_threshold > 500:
            recognizer.energy_threshold = 280
        actual_limit = phrase_time_limit or 14.0

    try:
        _flush_audio_buffer(microphone)

        if on_speaking_start:
            try: on_speaking_start()
            except Exception: pass

        if getattr(microphone, "stream", None) is not None:
            audio = recognizer.listen(microphone, timeout=timeout, phrase_time_limit=actual_limit)
        else:
            with microphone as source:
                audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=actual_limit)

        if on_speaking_end:
            try: on_speaking_end()
            except Exception: pass

        if not audio:
            return None

        text: Optional[str] = None

        if silent:
            try:
                candidate = recognizer.recognize_google(audio, language=language or "en-IN")
                if candidate and candidate.strip():
                    text = candidate.strip()
            except Exception:
                pass
        else:
            try:
                candidate = recognizer.recognize_google(audio, language=language or "en-IN")
                if candidate and candidate.strip():
                    text = candidate.strip()
            except Exception:
                pass

            if not text:
                try:
                    candidate = recognizer.recognize_google(audio, language="ur-PK")
                    if candidate and candidate.strip():
                        text = candidate.strip()
                except Exception:
                    pass

        if text:
            if not silent:
                print(f'  📝  You said: "{text}"')
            return text.lower().strip()

        return None

    except sr.WaitTimeoutError:
        if on_speaking_end:
            try: on_speaking_end()
            except Exception: pass
        return None
    except Exception as err:
        if on_speaking_end:
            try: on_speaking_end()
            except Exception: pass
        if not silent:
            logger.debug("Speech recognition cycle warning: %s", err)
        return None
