"""
main.py
-------
Tkinter GUI front-end for the voice assistant.

Layout:
  - Scrolling transcript of the conversation
  - Text entry + Send button (always works, no mic required)
  - "Listen" button that records one voice command via the microphone
  - Status bar showing what the assistant is currently doing

Threading model:
  - Microphone listening and TTS happen on background threads so the UI
    never freezes.
  - Reminders fire on a background timer thread.
  - All of the above communicate back to the GUI thread through a
    thread-safe queue, polled every 150ms via `root.after`.
"""

from __future__ import annotations

import queue
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext

import config
from assistant.nlp_engine import IntentMatcher
from assistant.registry import CommandRegistry, load_plugins
from assistant.commands import AppContext, register_builtin_commands
from assistant.reminder_scheduler import ReminderScheduler
from assistant.smart_home import SmartHomeController
from assistant.speech_engine import SpeechEngine

# Lazy-imported so the GUI still runs even if PyAudio/speech_recognition
# fails to install on the user's system (mic features degrade gracefully).


class VoiceAssistantApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(f"{config.ASSISTANT_NAME} — Voice Assistant")
        self.root.geometry("640x560")
        self.root.minsize(480, 420)

        # Thread-safe channel for background events (reminders firing, etc.)
        self._event_queue: "queue.Queue[str]" = queue.Queue()

        self._build_ui()
        self._init_backend()

        self.root.after(150, self._poll_events)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        self._append_transcript(f"{config.ASSISTANT_NAME}", _help_text())

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        container = tk.Frame(self.root, padx=10, pady=10)
        container.pack(fill=tk.BOTH, expand=True)

        self.transcript = scrolledtext.ScrolledText(
            container, wrap=tk.WORD, state=tk.DISABLED, font=("Segoe UI", 10)
        )
        self.transcript.pack(fill=tk.BOTH, expand=True, pady=(0, 8))
        self.transcript.tag_configure("user", foreground="#1a5fb4")
        self.transcript.tag_configure("assistant", foreground="#2e7d32")
        self.transcript.tag_configure("error", foreground="#c62828")

        input_row = tk.Frame(container)
        input_row.pack(fill=tk.X, pady=(0, 6))

        self.entry = tk.Entry(input_row, font=("Segoe UI", 11))
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=4)
        self.entry.bind("<Return>", lambda _e: self._on_send_text())

        send_btn = tk.Button(input_row, text="Send", width=8, command=self._on_send_text)
        send_btn.pack(side=tk.LEFT, padx=(6, 0))

        listen_row = tk.Frame(container)
        listen_row.pack(fill=tk.X)

        self.listen_btn = tk.Button(
            listen_row, text="🎤 Listen", width=12, command=self._on_listen_clicked
        )
        self.listen_btn.pack(side=tk.LEFT)

        self.status_label = tk.Label(listen_row, text="Ready.", anchor="w", fg="#555")
        self.status_label.pack(side=tk.LEFT, padx=(10, 0), fill=tk.X, expand=True)

    # ------------------------------------------------------------------
    # Backend construction
    # ------------------------------------------------------------------
    def _init_backend(self) -> None:
        self.nlp = IntentMatcher()
        self.registry = CommandRegistry()

        self.speech = SpeechEngine()
        if not self.speech.mic_available():
            self.status_label.config(text="No microphone detected — text input still works.")

        reminders = ReminderScheduler(on_fire=self._on_reminder_fire)
        smart_home = SmartHomeController()

        ctx = AppContext(
            reminders=reminders,
            smart_home=smart_home,
            confirm=self._confirm_action,
            assistant_name=config.ASSISTANT_NAME,
        )
        register_builtin_commands(self.registry, self.nlp, ctx)

        loaded = load_plugins(self.registry, self.nlp, config.PLUGIN_DIR)
        if loaded:
            self.status_label.config(text=f"Ready. ({loaded} custom plugin(s) loaded)")

    # ------------------------------------------------------------------
    # User-initiated actions
    # ------------------------------------------------------------------
    def _on_send_text(self) -> None:
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, tk.END)
        self._handle_utterance(text)

    def _on_listen_clicked(self) -> None:
        if not self.speech.mic_available():
            messagebox.showwarning(
                "Microphone unavailable",
                "No microphone was detected. You can still type commands below.",
            )
            return
        self.listen_btn.config(state=tk.DISABLED)
        self.status_label.config(text="Listening...")
        threading.Thread(target=self._listen_worker, daemon=True).start()

    def _listen_worker(self) -> None:
        result = self.speech.listen()
        if result.success and result.text:
            self.root.after(0, self._handle_utterance, result.text)
        else:
            self.root.after(0, self._on_listen_failed, result.error or "Unknown error.")

    def _on_listen_failed(self, error: str) -> None:
        self.status_label.config(text="Ready.")
        self.listen_btn.config(state=tk.NORMAL)
        self._append_transcript("System", error, tag="error")

    def _handle_utterance(self, text: str) -> None:
        self._append_transcript("You", text, tag="user")
        nlu_result = self.nlp.parse(text)
        response = self.registry.dispatch(nlu_result)
        self._append_transcript(config.ASSISTANT_NAME, response, tag="assistant")
        self.speech.speak(response)
        self.status_label.config(text="Ready.")
        self.listen_btn.config(state=tk.NORMAL)

    def _confirm_action(self, prompt: str) -> bool:
        """
        Blocking confirmation dialog used by sensitive commands (email,
        smart-home control) before they take effect. Because this runs on
        the GUI thread (command handlers are invoked from _handle_utterance,
        which is always scheduled onto the main thread), a plain modal
        dialog is safe here.
        """
        return messagebox.askyesno("Confirm action", prompt)

    # ------------------------------------------------------------------
    # Background events (reminders)
    # ------------------------------------------------------------------
    def _on_reminder_fire(self, message: str) -> None:
        # Called from a background Timer thread -- must not touch Tkinter
        # widgets directly. Push onto the thread-safe queue instead.
        self._event_queue.put(message)

    def _poll_events(self) -> None:
        try:
            while True:
                message = self._event_queue.get_nowait()
                reminder_text = f"⏰ Reminder: {message}"
                self._append_transcript(config.ASSISTANT_NAME, reminder_text, tag="assistant")
                self.speech.speak(reminder_text)
        except queue.Empty:
            pass
        finally:
            self.root.after(150, self._poll_events)

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------
    def _append_transcript(self, speaker: str, text: str, tag: str = "assistant") -> None:
        self.transcript.config(state=tk.NORMAL)
        self.transcript.insert(tk.END, f"{speaker}: ", (tag,))
        self.transcript.insert(tk.END, f"{text}\n\n")
        self.transcript.see(tk.END)
        self.transcript.config(state=tk.DISABLED)

    def _on_close(self) -> None:
        self.speech.shutdown()
        self.root.destroy()


def _help_text() -> str:
    return (
        "Hi, I'm your voice assistant. Click 'Listen' and speak, or type a "
        "command below and press Enter. Say 'help' any time to hear what I can do."
    )


def main() -> None:
    root = tk.Tk()
    app = VoiceAssistantApp(root)  # noqa: F841 (kept alive by Tk mainloop)
    root.mainloop()


if __name__ == "__main__":
    main()
