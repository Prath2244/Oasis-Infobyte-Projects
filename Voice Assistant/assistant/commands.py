"""
commands.py
------------
Registers all built-in voice commands (intents) with the CommandRegistry.
Each handler is a thin adapter between an NLUResult and the relevant
service module (weather_service, email_service, smart_home, etc).

Sensitive actions (sending email, controlling smart-home devices) always
go through `confirm(...)` before doing anything -- this is the app's
privacy/security guardrail against a misheard voice command silently
sending an email or changing a device state.
"""

from __future__ import annotations

import datetime
import webbrowser
from dataclasses import dataclass
from typing import Callable, Optional

import requests

from . import weather_service, email_service
from .nlp_engine import NLUResult, IntentMatcher
from .registry import CommandRegistry
from .reminder_scheduler import ReminderScheduler
from .smart_home import SmartHomeController


@dataclass
class AppContext:
    """Shared services/callbacks that command handlers may need."""
    reminders: ReminderScheduler
    smart_home: SmartHomeController
    confirm: Callable[[str], bool]  # ask the user yes/no, blocking
    assistant_name: str = "Nova"


def _search_wikipedia_summary(query: str) -> Optional[str]:
    """Uses Wikipedia's public REST API (no key required) for a short summary."""
    if not query:
        return None
    try:
        resp = requests.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(query)}",
            timeout=6,
            headers={"User-Agent": "python-voice-assistant/1.0"},
        )
    except requests.exceptions.RequestException:
        return None
    if resp.status_code != 200:
        return None
    try:
        data = resp.json()
        return data.get("extract")
    except ValueError:
        return None


def register_builtin_commands(registry: CommandRegistry, nlp: IntentMatcher, ctx: AppContext) -> None:

    @registry.register("greet")
    def _greet(result: NLUResult) -> str:
        return f"Hello! I'm {ctx.assistant_name}, your voice assistant. How can I help?"

    @registry.register("farewell")
    def _farewell(result: NLUResult) -> str:
        return "Goodbye! Talk to you soon."

    @registry.register("tell_time")
    def _tell_time(result: NLUResult) -> str:
        now = datetime.datetime.now().strftime("%I:%M %p")
        return f"It's currently {now}."

    @registry.register("tell_date")
    def _tell_date(result: NLUResult) -> str:
        today = datetime.date.today().strftime("%A, %B %d, %Y")
        return f"Today is {today}."

    @registry.register("web_search")
    def _web_search(result: NLUResult) -> str:
        query = result.entities.get("query") or result.raw_text
        if not query:
            return "What would you like me to search for?"
        url = f"https://www.google.com/search?q={requests.utils.quote(query)}"
        try:
            webbrowser.open(url)
        except Exception as exc:
            return f"I couldn't open the browser: {exc}"
        return f"Here's what I found for '{query}' in your browser."

    @registry.register("knowledge_query")
    def _knowledge_query(result: NLUResult) -> str:
        query = result.entities.get("query") or result.raw_text
        summary = _search_wikipedia_summary(query)
        if summary:
            return summary
        return (
            f"I couldn't find a direct answer for '{query}'. "
            "Want me to search the web for it instead?"
        )

    @registry.register("get_weather")
    def _get_weather(result: NLUResult) -> str:
        city = result.entities.get("city")
        if not city:
            return "Which city's weather would you like?"
        return weather_service.get_weather(city)

    @registry.register("send_email")
    def _send_email(result: NLUResult) -> str:
        to_address = result.entities.get("to")
        body = result.entities.get("body", "")
        if not to_address:
            return "Who should I send the email to? Please include an email address."
        prompt = f"Send an email to {to_address} saying: \"{body}\"?"
        if not ctx.confirm(prompt):
            return "Okay, I won't send that email."
        return email_service.send_email(to_address, subject="Message from voice assistant", body=body)

    @registry.register("set_reminder")
    def _set_reminder(result: NLUResult) -> str:
        message = result.entities.get("message")
        seconds_str = result.entities.get("seconds")
        if not message or not seconds_str:
            return "Tell me what to remind you about and when, e.g. 'remind me to stretch in 10 minutes'."
        seconds = int(seconds_str)
        ctx.reminders.add_reminder(message, seconds)
        minutes = seconds / 60
        return f"Okay, I'll remind you to {message} in about {minutes:.0f} minute(s)."

    @registry.register("smart_home")
    def _smart_home(result: NLUResult) -> str:
        device = result.entities.get("device")
        state = result.entities.get("state")
        if device == "thermostat" and state is not None and state.isdigit():
            prompt = f"Set the thermostat to {state} degrees?"
            if not ctx.confirm(prompt):
                return "Okay, leaving the thermostat as is."
            return ctx.smart_home.set_thermostat(int(state))
        if device and state in ("on", "off"):
            prompt = f"Turn {state} the {device}?"
            if not ctx.confirm(prompt):
                return f"Okay, leaving the {device} as is."
            return ctx.smart_home.set_power(device, state == "on")
        return f"Current status: {ctx.smart_home.status()}."

    @registry.register("help")
    def _help(result: NLUResult) -> str:
        return (
            "You can ask me things like: 'what time is it', 'what's the weather in "
            "Chennai', 'remind me to take a break in 5 minutes', 'send an email to "
            "someone@example.com saying hi', 'turn on the living room light', "
            "'search for python tutorials', or 'who is Alan Turing'."
        )
