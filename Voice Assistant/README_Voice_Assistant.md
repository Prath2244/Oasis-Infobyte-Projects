# Nova — Python Voice Assistant

An advanced, GUI-based voice assistant built in Python. Supports voice and
text input, natural-language command understanding, web search, weather
lookups, email sending, reminders, and a simulated smart-home controller —
plus a plugin system so you can add your own custom commands.

## Features

| Command | Example phrase |
|---|---|
| Greeting | "Hello" |
| Time / Date | "What time is it?" / "What's today's date?" |
| Web search | "Search for python tutorials" |
| General knowledge | "Who is Alan Turing?" / "Tell me about the moon" |
| Weather | "What's the weather in Chennai?" |
| Email | "Send an email to alex@example.com saying I'll be late" |
| Reminders | "Remind me to stretch in 10 minutes" |
| Smart home | "Turn on the living room light" / "Set the thermostat to 70" |
| Help | "What can you do?" |
| Custom (example plugin) | "Tell me a joke" |

## Architecture

```
main.py                    Tkinter GUI, wires everything together
config.py                  Loads settings/secrets from .env
assistant/
  speech_engine.py          Microphone STT (speech_recognition) + TTS (pyttsx3)
  nlp_engine.py             Rule-based intent classification + entity extraction
  registry.py                Command registry + plugin loader
  commands.py                 Built-in command handlers
  weather_service.py       OpenWeatherMap integration
  email_service.py          SMTP email sending
  reminder_scheduler.py    Timer-based reminders
  smart_home.py               Simulated smart-home device state
  plugins/                    Drop-in custom command plugins
```

Data flow for every command, voice or typed:
`raw text -> IntentMatcher.parse() -> NLUResult -> CommandRegistry.dispatch() -> handler -> response text -> spoken + shown`

## Setup

1. **Install system dependencies for audio** (required for PyAudio):
   - **Windows**: usually no extra step; if `pip install pyaudio` fails, install
     the prebuilt wheel matching your Python version from a trusted source.
   - **macOS**: `brew install portaudio`
   - **Linux (Debian/Ubuntu)**: `sudo apt-get install portaudio19-dev python3-pyaudio espeak`

2. **Install Python dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate   # venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

3. **Configure secrets:**
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and fill in:
   - `OPENWEATHER_API_KEY` — free key from https://openweathermap.org/api
   - `EMAIL_ADDRESS` / `EMAIL_APP_PASSWORD` — use a Gmail **App Password**
     (https://myaccount.google.com/apppasswords), never your real password

4. **Run it:**
   ```bash
   python main.py
   ```

The app works fully with typed text even if you skip the microphone setup —
useful for testing on a machine without a working mic.

## Adding your own commands (customization)

Drop a new `.py` file into `assistant/plugins/`. It will be auto-loaded on
startup if it defines a `register(registry, nlp)` function:

```python
# assistant/plugins/my_plugin.py
def register(registry, nlp):
    nlp.add_rule("my_intent", [r"\bdo the thing\b"])

    @registry.register("my_intent")
    def _handler(result):
        return "Doing the thing!"
```

See `assistant/plugins/example_joke_plugin.py` for a working example.

## Privacy & security notes

- API keys and email credentials are read only from environment variables
  (`.env`, which is git-ignored) — never hardcoded or logged.
- Use a Gmail **App Password**, not your real account password.
- Sending email or changing a smart-home device always asks for an explicit
  yes/no confirmation dialog before doing anything, so a misheard voice
  command can't silently take a real-world action.
- Voice audio is sent to Google's speech recognition API for transcription
  (via the `speech_recognition` library's default backend) — nothing is
  stored locally beyond the current session.
- The smart-home controller in this project is **simulated** (in-memory
  state only). Wiring it to real devices means integrating a hub API such
  as Philips Hue or Home Assistant — see the docstring in `smart_home.py`
  for extension points.

## Known limitations / next steps

- Reminders live only in memory and are lost on restart — persisting them
  to SQLite would be a good next step.
- Intent matching is rule-based (regex/keywords), which is transparent and
  fast but not as flexible as a trained NLU model — `nlp_engine.py` is
  designed so you can swap in spaCy or an LLM-based classifier later
  without changing any other file.
- Speech recognition requires an internet connection (Google's free API).
  For fully offline recognition, look at `Vosk` or `pocketsphinx`.
