# Weather — Desktop Weather App

A minimalist Tkinter desktop app that shows live weather for any city, or
for your current location via IP-based geolocation. Built on the free
Open-Meteo API — no API key required.

## Features

| Feature | Details |
|---|---|
| City search | Type a city name and press Enter |
| Current location | One click, uses IP geolocation (`geocoder`) |
| Live conditions | Temperature, humidity, wind speed, precipitation |
| Weather status | Color-coded label: Freezing / Cold / Mild / Warm / Hot |
| Unit toggle | Switch between °C and °F without a new request |
| Condition text | Human-readable sky condition (Clear, Overcast, Rain, Storm, etc.) |

## Tech Stack

- **GUI:** Tkinter (Python standard library)
- **Geocoding:** [Open-Meteo Geocoding API](https://open-meteo.com/en/docs/geocoding-api) (city name → lat/lon)
- **Forecast data:** [Open-Meteo Forecast API](https://open-meteo.com/en/docs)
- **IP location:** `geocoder`
- **HTTP:** `requests`

## Setup

```bash
pip install requests geocoder
python weather.py
```

No API key or `.env` file needed — Open-Meteo's free tier is used directly.

## Usage

1. Launch the app, type a city name in the search box, and press **Enter**.
2. Or click **Use Current Location** to fetch weather based on your IP address.
3. Click **°C / °F** to toggle temperature units for the currently loaded city.

## Known Limitations

- IP-based geolocation is approximate and can be inaccurate on VPNs or
  mobile networks.
- Weather condition codes are mapped to a small set of readable labels;
  not every Open-Meteo weather code is covered, so uncommon codes fall
  back to "Variable."
- No caching — every search or unit toggle re-reads from the last fetched
  data, but a new city always triggers a fresh network call.
