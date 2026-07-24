# Advanced Weather App

**Submitted by:** Rohan
**Track:** Python Programming
**Task:** 4 — Weather App (Advanced Tier)

A tkinter GUI weather app with icons, hourly/daily forecasts, and a unit toggle.

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Get a free API key at https://openweathermap.org/api and put it in
   `config.json`:
   ```json
   { "openweathermap_api_key": "your_key_here" }
   ```
   Note: newly created OpenWeatherMap keys can take up to a couple of hours
   to activate.

3. Run:
   ```
   python weather_gui.py
   ```

## Features

- City search with "Get Weather" button
- **Use My Location** button - auto-detects your city via IP address (ipinfo.io)
- Current conditions with weather icon, temperature, humidity, wind
- Hourly forecast (next ~6 hours, from the 3-hour forecast API)
- Daily forecast (next 5 days)
- Celsius / Fahrenheit toggle button
- All errors (city not found, bad API key, network issues) shown in the
  GUI itself - never printed to a terminal the user won't see

## Notes

- Uses OpenWeatherMap's free-tier `forecast` endpoint (3-hour steps) to
  build both the hourly and daily views, since the free tier doesn't
  include a dedicated daily-forecast endpoint.
- If Pillow/icons fail to load (e.g. no internet), the app still shows all
  text data - it just skips rendering the icon image.
