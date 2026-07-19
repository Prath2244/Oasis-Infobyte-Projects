"""
config.py
---------
Centralised configuration for the voice assistant.

SECURITY NOTE:
Never hardcode API keys, passwords, or tokens in source files. All secrets
are read from environment variables (loaded from a local .env file that is
NOT committed to version control). See .env.example for the variables you
need to set.
"""

import os
from dotenv import load_dotenv

# Load variables from a .env file in the project root, if present.
load_dotenv()


def _get(name: str, default: str = "") -> str:
    return os.environ.get(name, default)


# --- Wake word / assistant identity ---------------------------------------
ASSISTANT_NAME = _get("ASSISTANT_NAME", "Nova")
WAKE_WORD = _get("WAKE_WORD", "nova").lower()

# --- Speech settings ---------------------------------------------------
TTS_RATE = int(_get("TTS_RATE", "175"))
TTS_VOLUME = float(_get("TTS_VOLUME", "1.0"))
SPEECH_RECOGNITION_TIMEOUT = int(_get("SPEECH_RECOGNITION_TIMEOUT", "6"))
SPEECH_RECOGNITION_PHRASE_LIMIT = int(_get("SPEECH_RECOGNITION_PHRASE_LIMIT", "12"))

# --- Weather (OpenWeatherMap) -------------------------------------------
OPENWEATHER_API_KEY = _get("OPENWEATHER_API_KEY")
OPENWEATHER_UNITS = _get("OPENWEATHER_UNITS", "metric")  # metric | imperial

# --- Email (SMTP) --------------------------------------------------------
# For Gmail: use an App Password, never your real account password.
# https://myaccount.google.com/apppasswords
EMAIL_ADDRESS = _get("EMAIL_ADDRESS")
EMAIL_APP_PASSWORD = _get("EMAIL_APP_PASSWORD")
SMTP_SERVER = _get("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(_get("SMTP_PORT", "465"))

# --- Feature flags ---------------------------------------------------
# Tasks that touch the outside world (email, smart home) require explicit
# confirmation before executing, regardless of this flag.
REQUIRE_CONFIRMATION_FOR_SENSITIVE_ACTIONS = True

# Directory where users can drop their own command plugins for customization.
PLUGIN_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assistant", "plugins")
