"""
example_joke_plugin.py
------------------------
Example custom command plugin. Drop any .py file like this one into
assistant/plugins/ and it will be auto-loaded at startup -- no changes
to the core app needed. This is the "Customization" extension point.

Each plugin must define a module-level `register(registry, nlp)`
function.
"""

import random

_JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs.",
    "I told my computer I needed a break, and now it won't stop sending me KitKats.",
    "There are only 10 kinds of people: those who understand binary and those who don't.",
]


def register(registry, nlp):
    # Register a new intent pattern with the NLP engine...
    nlp.add_rule("tell_joke", [r"\btell me a joke\b", r"\bsay something funny\b"])

    # ...and a handler with the command registry.
    @registry.register("tell_joke")
    def _tell_joke(result):
        return random.choice(_JOKES)
