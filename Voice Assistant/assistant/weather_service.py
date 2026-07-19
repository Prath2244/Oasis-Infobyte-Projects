"""
weather_service.py
-------------------
Fetches current weather from OpenWeatherMap. All network/API failures are
caught and returned as a friendly message rather than propagated.
"""

from __future__ import annotations

import requests

import config

_BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_weather(city: str) -> str:
    if not config.OPENWEATHER_API_KEY:
        return (
            "Weather lookups aren't set up yet. Add an OPENWEATHER_API_KEY "
            "to your .env file to enable this."
        )

    params = {
        "q": city,
        "appid": config.OPENWEATHER_API_KEY,
        "units": config.OPENWEATHER_UNITS,
    }

    try:
        response = requests.get(_BASE_URL, params=params, timeout=6)
    except requests.exceptions.RequestException:
        return "I couldn't reach the weather service. Check your internet connection."

    if response.status_code == 401:
        return "The weather service rejected the request — the API key may be invalid."
    if response.status_code == 404:
        return f"I couldn't find weather data for '{city}'. Check the spelling."
    if response.status_code != 200:
        return f"The weather service returned an unexpected error (status {response.status_code})."

    try:
        data = response.json()
        description = data["weather"][0]["description"]
        temp = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
    except (KeyError, ValueError, IndexError):
        return "I received an unexpected response from the weather service."

    unit_symbol = "°C" if config.OPENWEATHER_UNITS == "metric" else "°F"
    return (
        f"It's currently {temp}{unit_symbol} in {city} with {description}. "
        f"Feels like {feels_like}{unit_symbol}, humidity {humidity}%."
    )
