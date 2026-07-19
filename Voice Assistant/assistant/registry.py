"""
registry.py
-----------
A small plugin/command registry. Built-in commands and user-added custom
commands both register themselves the same way, which is what satisfies
the "Customization" requirement: anyone can drop a .py file into
assistant/plugins/ that calls `register(registry, nlp)` to add a new
voice command without touching the core codebase.
"""

from __future__ import annotations

import importlib.util
import logging
import os
from typing import Callable, Dict

from .nlp_engine import IntentMatcher, NLUResult

logger = logging.getLogger("assistant.registry")

# A handler receives the parsed NLU result and returns the text response
# to display/speak. Handlers should never raise -- exceptions are caught
# by dispatch() and turned into a safe error message.
Handler = Callable[[NLUResult], str]


class CommandRegistry:
    def __init__(self) -> None:
        self._handlers: Dict[str, Handler] = {}

    def register(self, intent: str) -> Callable[[Handler], Handler]:
        """Decorator: @registry.register('tell_time')"""
        def decorator(func: Handler) -> Handler:
            self._handlers[intent] = func
            return func
        return decorator

    def register_func(self, intent: str, func: Handler) -> None:
        self._handlers[intent] = func

    def dispatch(self, result: NLUResult) -> str:
        handler = self._handlers.get(result.intent)
        if handler is None:
            return (
                "I'm not sure how to help with that yet. "
                "Say \"help\" to hear what I can do."
            )
        try:
            return handler(result)
        except Exception as exc:  # noqa: BLE001 - deliberately broad
            logger.exception("Command handler for intent '%s' failed", result.intent)
            return f"Something went wrong while handling that request: {exc}"

    def known_intents(self):
        return sorted(self._handlers.keys())


def load_plugins(registry: CommandRegistry, nlp: IntentMatcher, plugin_dir: str) -> int:
    """
    Loads every .py file in plugin_dir as a module and calls its
    register(registry, nlp) function if present. Returns the number of
    plugins successfully loaded. Broken plugins are skipped, not fatal.
    """
    if not os.path.isdir(plugin_dir):
        return 0

    loaded = 0
    for filename in os.listdir(plugin_dir):
        if not filename.endswith(".py") or filename.startswith("_"):
            continue
        path = os.path.join(plugin_dir, filename)
        module_name = f"assistant_plugin_{filename[:-3]}"
        try:
            spec = importlib.util.spec_from_file_location(module_name, path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)  # type: ignore[union-attr]
            if hasattr(module, "register"):
                module.register(registry, nlp)
                loaded += 1
        except Exception:
            logger.exception("Failed to load plugin %s", filename)
    return loaded
