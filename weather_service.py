"""
weather_service.py
-------------------
Fetches live weather data from the OpenWeatherMap API (free tier).
"""

import requests

BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_weather(city: str, api_key: str) -> str:
    """
    Fetch current weather for a city. Returns a human-readable sentence,
    or an error message if the lookup fails.
    """
    if not city:
        return "Please tell me which city you'd like the weather for."

    if not api_key or api_key == "YOUR_OPENWEATHERMAP_API_KEY":
        return "Weather lookup isn't configured yet. Please add your OpenWeatherMap API key to config.json."

    params = {"q": city, "appid": api_key, "units": "metric"}

    try:
        response = requests.get(BASE_URL, params=params, timeout=6)
    except requests.exceptions.RequestException:
        return "I couldn't reach the weather service. Please check your internet connection."

    if response.status_code == 404:
        return f"I couldn't find weather data for {city}. Please check the city name."
    if response.status_code == 401:
        return "The weather API key appears to be invalid."
    if response.status_code != 200:
        return "The weather service returned an unexpected error."

    data = response.json()
    temp_c = data["main"]["temp"]
    condition = data["weather"][0]["description"]
    humidity = data["main"]["humidity"]
    wind = data["wind"]["speed"]

    return (f"It's currently {temp_c:.1f} degrees Celsius in {city.title()} with {condition}. "
            f"Humidity is {humidity} percent and wind speed is {wind} meters per second.")
