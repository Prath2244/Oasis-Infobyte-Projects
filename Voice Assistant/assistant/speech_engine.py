"""
speech_engine.py
-----------------
Wraps speech-to-text (via the `speech_recognition` library, using the
microphone) and text-to-speech (via `pyttsx3`, fully offline) behind a
small, defensive API. All failure modes (no microphone, no internet,
unintelligible audio, TTS engine busy) are caught and turned into
predictable return values instead of raising.
"""

from __future__ import annotations

import queue
import threading
from dataclasses import dataclass
from typing import Optional

import speech_recognition as sr
import pyttsx3

import config


@dataclass
class ListenResult:
    """Outcome of a single listen() call."""
    success: bool
    text: Optional[str] = None
    error: Optional[str] = None  # human-readable reason for failure


class SpeechEngine:
    """Handles microphone input and spoken output for the assistant."""

    def __init__(self) -> None:
        self.recognizer = sr.Recognizer()
        self._mic_available = True
        try:
            self._microphone = sr.Microphone()
        except OSError as exc:
            # No microphone hardware / no PyAudio backend available.
            self._microphone = None
            self._mic_available = False
            self._mic_error = str(exc)

        # pyttsx3 engines are not thread-safe, so all speech goes through
        # a single background worker with a queue.
        self._speech_queue: "queue.Queue[str]" = queue.Queue()
        self._speech_thread = threading.Thread(target=self._speech_worker, daemon=True)
        self._speech_thread.start()

    # ------------------------------------------------------------------
    # Text-to-speech
    # ------------------------------------------------------------------
    def _speech_worker(self) -> None:
        engine = pyttsx3.init()
        engine.setProperty("rate", config.TTS_RATE)
        engine.setProperty("volume", config.TTS_VOLUME)
        while True:
            text = self._speech_queue.get()
            if text is None:
                break
            try:
                engine.say(text)
                engine.runAndWait()
            except Exception:
                # Never let a TTS failure crash the assistant; the GUI
                # transcript still shows the text even if audio fails.
                pass

    def speak(self, text: str) -> None:
        """Queue text to be spoken asynchronously (non-blocking)."""
        if text:
            self._speech_queue.put(text)

    # ------------------------------------------------------------------
    # Speech-to-text
    # ------------------------------------------------------------------
    def mic_available(self) -> bool:
        return self._mic_available

    def listen(self) -> ListenResult:
        """
        Listen on the microphone for a single utterance and transcribe it.
        Returns a ListenResult; never raises.
        """
        if not self._mic_available:
            return ListenResult(False, error=f"No microphone available: {self._mic_error}")

        try:
            with self._microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.4)
                audio = self.recognizer.listen(
                    source,
                    timeout=config.SPEECH_RECOGNITION_TIMEOUT,
                    phrase_time_limit=config.SPEECH_RECOGNITION_PHRASE_LIMIT,
                )
        except sr.WaitTimeoutError:
            return ListenResult(False, error="I didn't hear anything.")
        except OSError as exc:
            return ListenResult(False, error=f"Microphone error: {exc}")

        try:
            text = self.recognizer.recognize_google(audio)
            return ListenResult(True, text=text)
        except sr.UnknownValueError:
            return ListenResult(False, error="I couldn't understand that.")
        except sr.RequestError as exc:
            return ListenResult(False, error=f"Speech recognition service unavailable: {exc}")

    def shutdown(self) -> None:
        self._speech_queue.put(None)
