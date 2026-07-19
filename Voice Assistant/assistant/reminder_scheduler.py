"""
reminder_scheduler.py
----------------------
Schedules reminders using threading.Timer. Reminders live only in memory
for this simple version (documented limitation -- they don't survive an
app restart). A natural next step would be persisting them to a small
SQLite database.
"""

from __future__ import annotations

import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Callable, Dict


@dataclass
class Reminder:
    id: str
    message: str
    fire_at: float  # unix timestamp
    timer: threading.Timer = field(repr=False, compare=False)


class ReminderScheduler:
    def __init__(self, on_fire: Callable[[str], None]) -> None:
        """
        on_fire(message) is called (from a background thread!) when a
        reminder goes off. The caller is responsible for making this
        thread-safe with respect to the GUI (e.g. via a queue).
        """
        self._on_fire = on_fire
        self._reminders: Dict[str, Reminder] = {}
        self._lock = threading.Lock()

    def add_reminder(self, message: str, seconds: int) -> Reminder:
        if seconds <= 0:
            raise ValueError("Reminder delay must be a positive number of seconds.")

        reminder_id = str(uuid.uuid4())
        timer = threading.Timer(seconds, self._fire, args=(reminder_id,))
        timer.daemon = True
        reminder = Reminder(id=reminder_id, message=message, fire_at=time.time() + seconds, timer=timer)

        with self._lock:
            self._reminders[reminder_id] = reminder
        timer.start()
        return reminder

    def _fire(self, reminder_id: str) -> None:
        with self._lock:
            reminder = self._reminders.pop(reminder_id, None)
        if reminder:
            self._on_fire(reminder.message)

    def cancel(self, reminder_id: str) -> bool:
        with self._lock:
            reminder = self._reminders.pop(reminder_id, None)
        if reminder:
            reminder.timer.cancel()
            return True
        return False

    def active_reminders(self):
        with self._lock:
            return list(self._reminders.values())
