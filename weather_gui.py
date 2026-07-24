"""
weather_gui.py
---------------
Advanced Weather App - tkinter GUI with:
 - City search
 - Current weather with icon
 - Hourly forecast (next 6 hours)
 - Daily forecast (next 5 days)
 - Celsius / Fahrenheit toggle
 - Bonus: automatic location detection via IP (ipinfo.io)
 - All errors shown inside the GUI, not the terminal
"""

import json
import os
import io
import tkinter as tk
from tkinter import ttk

import requests

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")

CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
ICON_URL = "https://openweathermap.org/img/wn/{icon}@2x.png"
IPINFO_URL = "https://ipinfo.io/json"


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


class WeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Weather App")
        self.geometry("520x620")
        self.resizable(False, False)
        self.configure(bg="#eef3f8")

        self.config_data = load_config()
        self.api_key = self.config_data.get("openweathermap_api_key", "")
        self.unit = "metric"  # metric = Celsius, imperial = Fahrenheit
        self.icon_cache = {}  # keep PhotoImage refs alive

        self._build_ui()

    # ---------------- UI BUILD ----------------
    def _build_ui(self):
        top_frame = tk.Frame(self, bg="#eef3f8")
        top_frame.pack(pady=15)

        self.city_entry = ttk.Entry(top_frame, width=25, font=("Segoe UI", 12))
        self.city_entry.grid(row=0, column=0, padx=5)
        self.city_entry.bind("<Return>", lambda e: self.get_weather())

        ttk.Button(top_frame, text="Get Weather", command=self.get_weather).grid(row=0, column=1, padx=5)
        ttk.Button(top_frame, text="Use My Location", command=self.use_my_location).grid(row=0, column=2, padx=5)

        self.unit_var = tk.StringVar(value="°C")
        unit_btn = ttk.Button(self, text="Switch to °F", command=self.toggle_unit)
        unit_btn.pack(pady=(0, 10))
        self.unit_btn = unit_btn

        self.error_label = tk.Label(self, text="", fg="red", bg="#eef3f8", font=("Segoe UI", 10))
        self.error_label.pack()

        # Current conditions panel
        self.current_frame = tk.Frame(self, bg="white", bd=1, relief="solid")
        self.current_frame.pack(padx=20, pady=10, fill="x")

        self.icon_label = tk.Label(self.current_frame, bg="white")
        self.icon_label.grid(row=0, column=0, rowspan=3, padx=10, pady=10)

        self.city_label = tk.Label(self.current_frame, text="--", font=("Segoe UI", 16, "bold"), bg="white")
        self.city_label.grid(row=0, column=1, sticky="w", padx=10)

        self.temp_label = tk.Label(self.current_frame, text="--", font=("Segoe UI", 24), bg="white")
        self.temp_label.grid(row=1, column=1, sticky="w", padx=10)

        self.desc_label = tk.Label(self.current_frame, text="--", font=("Segoe UI", 11), bg="white")
        self.desc_label.grid(row=2, column=1, sticky="w", padx=10)

        self.details_label = tk.Label(self.current_frame, text="", font=("Segoe UI", 10), bg="white", justify="left")
        self.details_label.grid(row=3, column=0, columnspan=2, padx=10, pady=(0, 10), sticky="w")

        # Hourly forecast panel
        tk.Label(self, text="Next 6 Hours", font=("Segoe UI", 12, "bold"), bg="#eef3f8").pack(pady=(10, 0))
        self.hourly_frame = tk.Frame(self, bg="#eef3f8")
        self.hourly_frame.pack(pady=5)

        # Daily forecast panel
        tk.Label(self, text="Next 5 Days", font=("Segoe UI", 12, "bold"), bg="#eef3f8").pack(pady=(10, 0))
        self.daily_frame = tk.Frame(self, bg="#eef3f8")
        self.daily_frame.pack(pady=5)

    # ---------------- ACTIONS ----------------
    def toggle_unit(self):
        if self.unit == "metric":
            self.unit = "imperial"
            self.unit_var.set("°F")
            self.unit_btn.config(text="Switch to °C")
        else:
            self.unit = "metric"
            self.unit_var.set("°C")
            self.unit_btn.config(text="Switch to °F")
        # Refresh with new units if a city is already loaded
        if self.city_entry.get().strip():
            self.get_weather()

    def use_my_location(self):
        self.clear_error()
        try:
            resp = requests.get(IPINFO_URL, timeout=6)
            data = resp.json()
            city = data.get("city", "")
            if not city:
                self.show_error("Couldn't detect your location automatically.")
                return
            self.city_entry.delete(0, tk.END)
            self.city_entry.insert(0, city)
            self.get_weather()
        except requests.exceptions.RequestException:
            self.show_error("Couldn't reach the location service.")

    def get_weather(self):
        self.clear_error()
        city = self.city_entry.get().strip()

        if not city:
            self.show_error("Please enter a city name.")
            return

        if not self.api_key or self.api_key == "YOUR_OPENWEATHERMAP_API_KEY":
            self.show_error("Add your OpenWeatherMap API key to config.json first.")
            return

        try:
            current = self._fetch_current(city)
            forecast = self._fetch_forecast(city)
        except requests.exceptions.RequestException:
            self.show_error("Network error - couldn't reach the weather service.")
            return
        except CityNotFoundError:
            self.show_error(f"City '{city}' not found. Check the spelling.")
            return
        except InvalidAPIKeyError:
            self.show_error("Invalid API key. Check config.json.")
            return

        self._render_current(current)
        self._render_hourly(forecast)
        self._render_daily(forecast)

    # ---------------- API CALLS ----------------
    def _fetch_current(self, city):
        params = {"q": city, "appid": self.api_key, "units": self.unit}
        resp = requests.get(CURRENT_URL, params=params, timeout=8)
        if resp.status_code == 404:
            raise CityNotFoundError()
        if resp.status_code == 401:
            raise InvalidAPIKeyError()
        resp.raise_for_status()
        return resp.json()

    def _fetch_forecast(self, city):
        params = {"q": city, "appid": self.api_key, "units": self.unit}
        resp = requests.get(FORECAST_URL, params=params, timeout=8)
        if resp.status_code == 404:
            raise CityNotFoundError()
        if resp.status_code == 401:
            raise InvalidAPIKeyError()
        resp.raise_for_status()
        return resp.json()

    # ---------------- RENDERING ----------------
    def _render_current(self, data):
        city_name = data.get("name", "Unknown")
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"].title()
        icon_code = data["weather"][0]["icon"]
        humidity = data["main"]["humidity"]
        wind = data["wind"]["speed"]
        unit_symbol = "°C" if self.unit == "metric" else "°F"

        self.city_label.config(text=city_name)
        self.temp_label.config(text=f"{temp:.1f}{unit_symbol}")
        self.desc_label.config(text=desc)
        self.details_label.config(text=f"Humidity: {humidity}%   |   Wind: {wind} {'m/s' if self.unit=='metric' else 'mph'}")

        self._set_icon(self.icon_label, icon_code)

    def _render_hourly(self, forecast_data):
        for widget in self.hourly_frame.winfo_children():
            widget.destroy()

        # OpenWeatherMap free forecast API gives 3-hour steps; take the first 2 entries (~6 hrs)
        entries = forecast_data["list"][:2]
        unit_symbol = "°C" if self.unit == "metric" else "°F"

        col = 0
        for entry in entries:
            time_str = entry["dt_txt"].split(" ")[1][:5]
            temp = entry["main"]["temp"]
            icon_code = entry["weather"][0]["icon"]

            box = tk.Frame(self.hourly_frame, bg="white", bd=1, relief="solid", padx=10, pady=8)
            box.grid(row=0, column=col, padx=6)

            tk.Label(box, text=time_str, bg="white", font=("Segoe UI", 9)).pack()
            icon_lbl = tk.Label(box, bg="white")
            icon_lbl.pack()
            self._set_icon(icon_lbl, icon_code, size=(40, 40))
            tk.Label(box, text=f"{temp:.0f}{unit_symbol}", bg="white", font=("Segoe UI", 10, "bold")).pack()

            col += 1

    def _render_daily(self, forecast_data):
        for widget in self.daily_frame.winfo_children():
            widget.destroy()

        # Group 3-hour entries by date, take midday reading as representative
        daily = {}
        for entry in forecast_data["list"]:
            date_str, time_str = entry["dt_txt"].split(" ")
            if date_str not in daily and time_str.startswith("12:"):
                daily[date_str] = entry
        # Fallback: if no 12:00 entries found, just take first entry per date
        if not daily:
            for entry in forecast_data["list"]:
                date_str = entry["dt_txt"].split(" ")[0]
                daily.setdefault(date_str, entry)

        unit_symbol = "°C" if self.unit == "metric" else "°F"
        row = 0
        for date_str, entry in list(daily.items())[:5]:
            temp = entry["main"]["temp"]
            icon_code = entry["weather"][0]["icon"]
            desc = entry["weather"][0]["description"].title()

            box = tk.Frame(self.daily_frame, bg="white", bd=1, relief="solid", padx=10, pady=6)
            box.grid(row=row, column=0, pady=3, sticky="ew")

            tk.Label(box, text=date_str, bg="white", width=12, anchor="w", font=("Segoe UI", 9)).grid(row=0, column=0)
            icon_lbl = tk.Label(box, bg="white")
            icon_lbl.grid(row=0, column=1, padx=8)
            self._set_icon(icon_lbl, icon_code, size=(30, 30))
            tk.Label(box, text=desc, bg="white", width=18, anchor="w", font=("Segoe UI", 9)).grid(row=0, column=2)
            tk.Label(box, text=f"{temp:.0f}{unit_symbol}", bg="white", font=("Segoe UI", 10, "bold")).grid(row=0, column=3, padx=8)

            row += 1

    def _set_icon(self, label_widget, icon_code, size=(70, 70)):
        if not PIL_AVAILABLE:
            label_widget.config(text="[icon]")
            return
        try:
            cache_key = (icon_code, size)
            if cache_key not in self.icon_cache:
                resp = requests.get(ICON_URL.format(icon=icon_code), timeout=6)
                img = Image.open(io.BytesIO(resp.content)).resize(size)
                self.icon_cache[cache_key] = ImageTk.PhotoImage(img)
            label_widget.config(image=self.icon_cache[cache_key])
        except Exception:
            label_widget.config(text="")

    # ---------------- ERROR HANDLING ----------------
    def show_error(self, message):
        self.error_label.config(text=message)

    def clear_error(self):
        self.error_label.config(text="")


class CityNotFoundError(Exception):
    pass


class InvalidAPIKeyError(Exception):
    pass


if __name__ == "__main__":
    app = WeatherApp()
    app.mainloop()
