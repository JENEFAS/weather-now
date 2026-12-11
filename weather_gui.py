#!/usr/bin/env python3
"""
Weather Now - a desktop weather app built with Python + Tkinter.

Features
  * Search any city in the world (free Open-Meteo API, no API key needed)
  * Current conditions + 5-day forecast
  * Hand-drawn weather icons (no image files or emoji fonts needed)
  * Background colour changes with the weather and day/night
  * Celsius / Fahrenheit toggle
  * Network calls run in a background thread, so the window never freezes

Run:   pip install requests
       python weather_gui.py
"""

import ctypes
import math
import queue
import sys
import threading
import tkinter as tk
from datetime import datetime

import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
DEFAULT_CITY = "Tiruchirappalli"
FONT = "Segoe UI"

# App logo (128x128 PNG, embedded so no extra files are needed at runtime)
ICON_B64 = (
    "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"
    "lRITlW2moXbYpNNPOHXFYytar77p4RvDyBQrlmBICfZU+MYarZT+y1833n3xJ35xz7ATjsgfPvWo"
    "92nfT66K6p+snPLAiXtBaWSpVLcxRGxsXMO4UeePOXXKiFu/98RLX/vhU1+LjQ2VQpkhS/BGPt9Z"
    "a63WSj/+/KZ7Tr540fdzTTBx3okn54c3T49KRStKqWo08GhkqZ72/uuwlo+IQ/X2G/TvUWLjyGXq"
    "c/l0rk42vbT8qXsfWLvZT6kVx08feWzg67S1mO1c2NDazuRrlXB7f1y2/mcnX7zoBw3DAr9xzOjG"
    "KXPfeo0IKZyVZPVDRiixzjmw/67nfOJLW6JifIlOBQ3OWMs+9ZjuCAZElJjY2Jqmusko/8Ww/bWN"
    "9zy0dvOq9Z2PnTTrsAm1NcHwJEQcUgTnHM45m8wJFFUsx1t/cPfyWy647Od3jzyqMVfqKYZvff95"
    "V2cbasfH5dCJqP7eImV1KlAujldnG9L/pr4/T0pK8YCXFic4W7XcUPJSauIJMz5bN3bciGHD0vKz"
    "P63dctS5t7f87tE1PwwjU1AKXVEEmyycOzRqyZy1WGNtIniVxOHLV7ctueCf7/mXy6+5/49jZo2q"
    "a1u/qevkD//Dx+sOa5wZFYpWKdX/3A3OemlxSvHA9+dJSQAuuqv4Ti+Xvi/qLiX+pd+xS3LXpXXW"
    "+um0Kvf0rHv8p/cv7Niwri3T0Fiz4am1W//hoqPH/MuHjzv76IlNJ2VSXsNOxIfjICwr1MnW7rC/"
    "cWyiV17rfuLWXz7/6y/f+Oe/pUfXZppqM3rD6vWdb//UBz4x7MhRZ4c9ZSOgk0ob6a/mWT+XVnF3"
    "6cyfXpC5X3BOzvotQW0Y/s0LvAlxGCUhRvVU3fqZtAoLxdf+et9DX3vxL8tWjpk0pmHdaz2laE1b"
    "8YTTjxz2yfnTZp04feSskc3Zidm016SVOqgnBhXLcfuWrcVX//pS27If3//CUz+686+vEgRqzFFN"
    "uc6NbT3O8/SpH3zvJ+rHDD8t7ClboRLy9d/dWC/wJQ7jVZ1BMO3eswll7mLnLZkn8ft/Ff5zkPe/"
    "Ue4ox6LEq9bxSyZ/J5bAROXCmmdf+u7jP7l3cU1jbVDbkM9uaS+Ue1ZtKZLSjH/LyPwps0Y0Tz2i"
    "qXH08JpGXyvNQTMn1LF+S7H9pbUd7Y88s2HzU8+s76S9HDGqNj1mZF0mLkfRplfXd0057fjJU047"
    "/mPZhtykcnfJiii1+7vB91wOzro4VZfywq7ocz85P/jm3MXO6yUAmX8fDTqOViiRJmus26P7zvb4"
    "3cEZ65TniZfSdGxoffj5B5f+eNVjT7+aq8unaoflMihPurrK8db2UkRXKaYUHXzsYVoralK6tiHj"
    "5/Np31ci3Z2FcvuG1sKwI0bXTz/7bec0jRl5gRf4flQsW5FqdlY6q7QS61yr8fzJi86knd6j1WsF"
    "LvpF+NlMg39jaWsYi5KqT2qsIDwX1AQqLIalzo3tf1jzzPMPvvzY314udveEmWzKT9fm/JTveSql"
    "lEZjgIPBHxjAxtZGYWjKPcWo2F2IUFqNPvqo4RPmTD+paczIs1O16WFRIcYl4LCqmVRnXZyuD7xi"
    "e3TlT98T3NQr84ptddLikOcW4elM9JSf9qbG5cjs8r6zKuACpT3lZzVhIXLlnuLzXZvbnmp9deML"
    "bWtf29i1eWt3uaunbGzsDg7xg9bgZ7NBTUM+2zT6sObG0SMm1B3ePDOdy05P1aSycQgmLCeCr3o9"
    "nTNeytdRKX7OFP1ZU+cTLxQcyLbL5+ff6fSiC8Vc/KvwRC+j/2JCGzvntFR7ilTFpbvKUqKUl/ZQ"
    "HsRliEvlgjG2w0ZRh3XOSOX+jMGuAIIT5Xl5z/dqte/XeZlkPmxcdpg4soKIqOpXUjrnnIgYHSgv"
    "LpqT7jg/eLhX1uyMrnr/4h9/FbakGv0Fpa1xJIK/H8gQW7kXWonnidKSIBDhYMKAOJvcKWlNjKuU"
    "+G7j9AZqb4nS9Z5fbosW/Pj8YOH2wufvt9bJ3MUP6iXz5sX/eE/421TeP6vcEQ0IHngDnAAHZWF5"
    "ct2X7KcBzQnq971yV3Tvj88Jzp67eLG3ZN5phu0sqryOBKRlAbJmFjVhxvzZT+vp5e54vyrB0KqS"
    "8HOeF5XMX4OiPnnMU/QsXICr3EzZt9TrBIwO4Nb3SFdPd+nMuGyeS+U9D+ei/mYJhp798AjgXJTK"
    "e15cNs/1dJfOvPU90rW9bHeK0F9/9fqKD/3ajbQZc5+f1jPKnXEsMmQJDuiT71ycqvW8qGSeUUV9"
    "5vfPlQ07+/09UoDtleAD97haHdg7gpw6p9xhrXOW6pIUQ6v/grdWRJGqUyrstveYUF38o3Okc3fC"
    "f0MFAGhpcWrhwqQp8YO/dy1KuwWihKhoYhE0MtQE9mYfeecwfkZ7zjqskQU/eLss3Fl2+6wA2wPD"
    "hQvFXnp/OFcH/o1+hmOiHjCRjUnKk4cswn6VOxaH1b7y/BqIiiwzYXTl7e8MlrS0OPV6gG/fFaCy"
    "kjBiXnzWTS41/Ghzhdb6Wi/DyLgEcdlakd4OdhlShgGhEpyt3LuhvJRSXhriIhuMMV/d9Ky++d7P"
    "SrlXRntOUO3l2t6nXHKfG+6nuBTs5TqlpiiVsHkmdCSURzK/Qhwy5Cr2hcLDbRsCJloHgpdKbhIx"
    "Zbsc1HejMrf/8EzZtLNsBkwBegmN+Q61SJI3m3+nC7LD4tOVeBc4mIflSC+D4MCaRBWcHRoctcdC"
    "qUxbF53coo5AXMShWCmw2Lr4rsJm7w+LLpQQYL5zepFg2QfKvJ/lJU7mPoheMk/6TM7Hl7psXGKm"
    "s5zgLMeJY5J1jBJHA4oMlqFS0F3b+ISZsRSd0K6EdU54QRRPiOIRL83T35kthW0u2XlLTsPsia/f"
    "1fr/2V8JI2xqzgsAAAAASUVORK5CYII="
)

# WMO weather code -> (description, icon kind)
WEATHER_CODES = {
    0: ("Clear sky", "clear"),
    1: ("Mainly clear", "clear"),
    2: ("Partly cloudy", "partly"),
    3: ("Overcast", "cloudy"),
    45: ("Fog", "fog"),
    48: ("Freezing fog", "fog"),
    51: ("Light drizzle", "rain"),
    53: ("Drizzle", "rain"),
    55: ("Heavy drizzle", "rain"),
    56: ("Freezing drizzle", "rain"),
    57: ("Freezing drizzle", "rain"),
    61: ("Light rain", "rain"),
    63: ("Rain", "rain"),
    65: ("Heavy rain", "rain"),
    66: ("Freezing rain", "rain"),
    67: ("Freezing rain", "rain"),
    71: ("Light snow", "snow"),
    73: ("Snow", "snow"),
    75: ("Heavy snow", "snow"),
    77: ("Snow grains", "snow"),
    80: ("Rain showers", "rain"),
    81: ("Heavy showers", "rain"),
    82: ("Violent showers", "rain"),
    85: ("Snow showers", "snow"),
    86: ("Heavy snow showers", "snow"),
    95: ("Thunderstorm", "storm"),
    96: ("Thunderstorm, hail", "storm"),
    99: ("Severe thunderstorm", "storm"),
}

# icon kind -> (day background, night background)
THEMES = {
    "clear": ("#2F80ED", "#0E1A3D"),
    "partly": ("#4F8FC9", "#1A2747"),
    "cloudy": ("#6C7A89", "#2B3341"),
    "fog": ("#8593A0", "#3A4450"),
    "rain": ("#3F6080", "#1E2B3B"),
    "snow": ("#7BA3C4", "#2F4358"),
    "storm": ("#38405A", "#1B1E2D"),
}


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def describe(code):
    return WEATHER_CODES.get(code, ("Unknown", "cloudy"))


def blend(color, other, t):
    """Mix two #RRGGBB colours. t=0 -> color, t=1 -> other."""
    a = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(other[i:i + 2], 16) for i in (1, 3, 5)]
    mixed = [round(x + (y - x) * t) for x, y in zip(a, b)]
    return "#{:02X}{:02X}{:02X}".format(*mixed)


def draw_icon(c, kind, size, night=False):
    """Draw a weather icon on canvas `c` using simple shapes."""
    c.delete("all")
    k = size / 100.0
    line_w = max(2, 4 * k)

    def P(*v):
        return [x * k for x in v]

    def oval(x1, y1, x2, y2, fill):
        c.create_oval(*P(x1, y1, x2, y2), fill=fill, outline="")

    def cloud(dx=0, dy=0, fill="#FFFFFF"):
        oval(16 + dx, 46 + dy, 46 + dx, 76 + dy, fill)
        oval(30 + dx, 26 + dy, 72 + dx, 70 + dy, fill)
        oval(54 + dx, 42 + dy, 86 + dx, 76 + dy, fill)
        c.create_rectangle(*P(31 + dx, 56 + dy, 70 + dx, 76 + dy),
                           fill=fill, outline="")

    def sun(cx, cy, r):
        for i in range(8):
            a = math.radians(i * 45)
            c.create_line(
                *P(cx + math.cos(a) * (r + 7), cy + math.sin(a) * (r + 7),
                   cx + math.cos(a) * (r + 17), cy + math.sin(a) * (r + 17)),
                fill="#FFD43B", width=line_w, capstyle="round")
        oval(cx - r, cy - r, cx + r, cy + r, "#FFD43B")

    def moon(cx, cy, r):
        oval(cx - r, cy - r, cx + r, cy + r, "#F4F1DE")
        shift = r * 0.7
        oval(cx - r + shift, cy - r - r * 0.2,
             cx + r + shift, cy + r - r * 0.2, c.cget("bg"))

    if kind == "clear":
        moon(50, 50, 26) if night else sun(50, 50, 20)
    elif kind == "partly":
        moon(62, 38, 17) if night else sun(64, 36, 14)
        cloud(-4, 8)
    elif kind == "cloudy":
        cloud(8, -8, "#C5CED8")
        cloud(-6, 10, "#FFFFFF")
    elif kind == "fog":
        cloud(0, -12, "#E5EAF0")
        for y in (72, 82, 92):
            c.create_line(*P(20, y, 80, y), fill="#FFFFFF",
                          width=line_w, capstyle="round")
    elif kind == "rain":
        cloud(0, -14, "#C9D3DE")
        for x in (30, 48, 66):
            c.create_line(*P(x + 4, 66, x - 3, 86), fill="#7CC4FF",
                          width=line_w, capstyle="round")
    elif kind == "snow":
        cloud(0, -14, "#E6EDF5")
        for x, y in ((28, 74), (50, 80), (72, 74), (39, 92), (61, 92)):
            oval(x - 3.5, y - 3.5, x + 3.5, y + 3.5, "#FFFFFF")
    elif kind == "storm":
        cloud(0, -14, "#9AA5B4")
        c.create_polygon(*P(54, 50, 38, 76, 50, 76, 44, 98, 68, 66, 55, 66, 62, 50),
                         fill="#FFD43B", outline="")


# --------------------------------------------------------------------------
# API calls
# --------------------------------------------------------------------------
def find_city(name):
    resp = requests.get(GEOCODE_URL,
                        params={"name": name, "count": 1, "language": "en"},
                        timeout=10)
    resp.raise_for_status()
    results = resp.json().get("results")
    if not results:
        raise ValueError(f"Couldn't find a city called '{name}'.")
    r = results[0]
    return r["name"], r.get("country", ""), r["latitude"], r["longitude"]


def get_weather(lat, lon, fahrenheit):
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,"
                   "wind_speed_10m,weather_code,is_day",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,"
                 "precipitation_probability_max,sunrise,sunset",
        "timezone": "auto",
        "forecast_days": 5,
        "temperature_unit": "fahrenheit" if fahrenheit else "celsius",
        "wind_speed_unit": "mph" if fahrenheit else "kmh",
    }
    resp = requests.get(FORECAST_URL, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


# --------------------------------------------------------------------------
# The app
# --------------------------------------------------------------------------
class WeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Weather Now")
        self._set_icon()
        self.geometry("820x650")
        self.minsize(820, 620)

        self.units = tk.IntVar(value=0)       # 0 = Celsius, 1 = Fahrenheit
        self.results = queue.Queue()
        self.place = None                     # (city, country, lat, lon)
        self.roles = []                       # (widget, "bg" | "card" | "tile")
        self.icons = []                       # (canvas, size) to redraw
        self.current_kind, self.current_night = "clear", False

        self._build_ui()
        self._apply_theme("clear", False)
        self.after(100, self._poll_results)

        self.entry.insert(0, DEFAULT_CITY)
        self.search()

    def _set_icon(self):
        try:
            self._icon_img = tk.PhotoImage(data=ICON_B64)   # keep a reference
            self.iconphoto(True, self._icon_img)
        except tk.TclError:
            pass

    # ----- UI construction -------------------------------------------------
    def _reg(self, widget, role):
        self.roles.append((widget, role))
        return widget

    def _label(self, parent, role, **kw):
        kw.setdefault("fg", "#FFFFFF")
        return self._reg(tk.Label(parent, **kw), role)

    def _build_ui(self):
        # --- status bar (created first so it always keeps its space)
        self.status = self._label(self, "bg", text="", font=(FONT, 10),
                                  fg="#E3ECF7", anchor="w")
        self.status.pack(side="bottom", fill="x", padx=30, pady=(0, 10))

        # --- search bar
        top = self._reg(tk.Frame(self), "bg")
        top.pack(fill="x", padx=28, pady=(24, 8))

        self.entry = tk.Entry(top, font=(FONT, 14), relief="flat", bd=0,
                              bg="#FFFFFF", fg="#1F2937",
                              insertbackground="#1F2937")
        self.entry.pack(side="left", fill="x", expand=True, ipady=9,
                        padx=(0, 10))
        self.entry.bind("<Return>", lambda e: self.search())

        tk.Button(top, text="Search", font=(FONT, 11, "bold"), relief="flat",
                  bg="#111827", fg="#FFFFFF", activebackground="#374151",
                  activeforeground="#FFFFFF", cursor="hand2", padx=18,
                  command=self.search).pack(side="left", ipady=5, padx=(0, 10))

        self.unit_btns = {}
        for text, val in (("°C", 0), ("°F", 1)):
            b = tk.Button(top, text=text, font=(FONT, 11, "bold"),
                          relief="flat", width=4, cursor="hand2",
                          command=lambda v=val: self.set_units(v))
            b.pack(side="left", ipady=5)
            self.unit_btns[val] = b
        self._style_unit_buttons()

        # --- current weather card
        card = self._reg(tk.Frame(self), "card")
        card.pack(fill="x", padx=28, pady=6)

        left = self._reg(tk.Frame(card), "card")
        left.pack(side="left", padx=28, pady=14, fill="y")
        self.city_lbl = self._label(left, "card", text="", font=(FONT, 24, "bold"),
                                    anchor="w")
        self.city_lbl.pack(anchor="w")
        self.date_lbl = self._label(left, "card", text="", font=(FONT, 11),
                                    fg="#E3ECF7")
        self.date_lbl.pack(anchor="w")
        self.temp_lbl = self._label(left, "card", text="--", font=(FONT, 48, "bold"))
        self.temp_lbl.pack(anchor="w", pady=(6, 0))
        self.cond_lbl = self._label(left, "card", text="", font=(FONT, 16))
        self.cond_lbl.pack(anchor="w")

        self.big_icon = self._reg(tk.Canvas(card, width=140, height=140,
                                            highlightthickness=0), "card")
        self.big_icon.pack(side="right", padx=36)
        self.icons.append((self.big_icon, 140))

        # --- detail tiles
        tiles = self._reg(tk.Frame(self), "bg")
        tiles.pack(fill="x", padx=28, pady=(0, 8))
        self.detail_vals = {}
        for i, name in enumerate(("Feels like", "Humidity", "Wind", "Sunset")):
            tiles.columnconfigure(i, weight=1, uniform="tile")
            t = self._reg(tk.Frame(tiles), "card")
            t.grid(row=0, column=i, sticky="nsew",
                   padx=(0 if i == 0 else 5, 0 if i == 3 else 5))
            self._label(t, "card", text=name.upper(), font=(FONT, 8, "bold"),
                        fg="#DCE6F2").pack(pady=(8, 0))
            v = self._label(t, "card", text="--", font=(FONT, 15, "bold"))
            v.pack(pady=(2, 8))
            self.detail_vals[name] = v

        # --- 5-day forecast
        self._label(self, "bg", text="5-DAY FORECAST", font=(FONT, 10, "bold"),
                    fg="#E3ECF7", anchor="w").pack(fill="x", padx=30,
                                                   pady=(10, 4))
        row = self._reg(tk.Frame(self), "bg")
        row.pack(fill="x", padx=28)
        self.days = []
        for i in range(5):
            row.columnconfigure(i, weight=1, uniform="day")
            d = self._reg(tk.Frame(row), "card")
            d.grid(row=0, column=i, sticky="nsew",
                   padx=(0 if i == 0 else 5, 0 if i == 4 else 5))
            name = self._label(d, "card", text="", font=(FONT, 11, "bold"))
            name.pack(pady=(10, 2))
            icon = self._reg(tk.Canvas(d, width=64, height=64,
                                       highlightthickness=0), "card")
            icon.pack()
            self.icons.append((icon, 64))
            hi = self._label(d, "card", text="", font=(FONT, 14, "bold"))
            hi.pack(pady=(6, 0))
            lo = self._label(d, "card", text="", font=(FONT, 11), fg="#DCE6F2")
            lo.pack()
            rain = self._label(d, "card", text="", font=(FONT, 9), fg="#DCE6F2")
            rain.pack(pady=(2, 10))
            self.days.append((name, icon, hi, lo, rain))

    # ----- theming ---------------------------------------------------------
    def _apply_theme(self, kind, night):
        day_bg, night_bg = THEMES[kind]
        bg = night_bg if night else day_bg
        card = blend(bg, "#FFFFFF", 0.14)
        tile = blend(bg, "#000000", 0.12)
        self.configure(bg=bg)
        colors = {"bg": bg, "card": card, "tile": tile}
        for widget, role in self.roles:
            widget.configure(bg=colors[role])
        self.current_kind, self.current_night = kind, night

    # ----- actions ---------------------------------------------------------
    def _style_unit_buttons(self):
        for val, b in self.unit_btns.items():
            selected = self.units.get() == val
            bg = "#111827" if selected else "#FFFFFF"
            fg = "#FFFFFF" if selected else "#1F2937"
            b.config(bg=bg, fg=fg, activebackground=bg, activeforeground=fg)

    def set_units(self, val):
        if self.units.get() == val:
            return
        self.units.set(val)
        self._style_unit_buttons()
        self.refresh()

    def search(self):
        name = self.entry.get().strip()
        if not name:
            self.status.config(text="Please type a city name.")
            return
        self.status.config(text=f"Searching for {name}...")
        self._start_worker(name, None)

    def refresh(self):
        """Re-fetch for the same place (used when switching units)."""
        if self.place:
            self.status.config(text="Updating...")
            self._start_worker(None, self.place)

    def _start_worker(self, name, place):
        fahrenheit = bool(self.units.get())
        threading.Thread(target=self._worker,
                         args=(name, place, fahrenheit),
                         daemon=True).start()

    def _worker(self, name, place, fahrenheit):
        try:
            if place is None:
                place = find_city(name)
            data = get_weather(place[2], place[3], fahrenheit)
            self.results.put(("ok", place, data, fahrenheit))
        except ValueError as e:
            self.results.put(("error", str(e)))
        except requests.exceptions.ConnectionError:
            self.results.put(("error", "No internet connection."))
        except requests.exceptions.Timeout:
            self.results.put(("error", "The request timed out. Try again."))
        except Exception as e:  # noqa: BLE001
            self.results.put(("error", f"Something went wrong: {e}"))

    def _poll_results(self):
        try:
            while True:
                msg = self.results.get_nowait()
                if msg[0] == "ok":
                    self._show(*msg[1:])
                else:
                    self.status.config(text=msg[1])
        except queue.Empty:
            pass
        self.after(100, self._poll_results)

    # ----- rendering -------------------------------------------------------
    def _show(self, place, data, fahrenheit):
        self.place = place
        city, country, _, _ = place
        unit = "°F" if fahrenheit else "°C"
        wind_unit = "mph" if fahrenheit else "km/h"
        cur, daily = data["current"], data["daily"]

        desc, kind = describe(cur["weather_code"])
        night = not cur.get("is_day", 1)
        self._apply_theme(kind, night)

        when = datetime.strptime(cur["time"], "%Y-%m-%dT%H:%M")
        self.city_lbl.config(text=f"{city}, {country}" if country else city)
        self.date_lbl.config(text=when.strftime("%A, %d %B  •  %I:%M %p"))
        self.temp_lbl.config(text=f"{round(cur['temperature_2m'])}{unit}")
        self.cond_lbl.config(text=desc)
        draw_icon(self.big_icon, kind, 140, night)

        sunset = datetime.strptime(daily["sunset"][0], "%Y-%m-%dT%H:%M")
        self.detail_vals["Feels like"].config(
            text=f"{round(cur['apparent_temperature'])}{unit}")
        self.detail_vals["Humidity"].config(
            text=f"{cur['relative_humidity_2m']}%")
        self.detail_vals["Wind"].config(
            text=f"{round(cur['wind_speed_10m'])} {wind_unit}")
        self.detail_vals["Sunset"].config(text=sunset.strftime("%I:%M %p"))

        for i, (name, icon, hi, lo, rain) in enumerate(self.days):
            day = datetime.strptime(daily["time"][i], "%Y-%m-%d")
            _, dkind = describe(daily["weather_code"][i])
            name.config(text="Today" if i == 0 else day.strftime("%a"))
            hi.config(text=f"{round(daily['temperature_2m_max'][i])}°")
            lo.config(text=f"{round(daily['temperature_2m_min'][i])}°")
            prob = daily["precipitation_probability_max"][i]
            rain.config(text=f"Rain {prob}%" if prob is not None else "")
            draw_icon(icon, dkind, 64, False)

        self.status.config(text=f"Updated {datetime.now():%I:%M %p}  •  "
                                f"Data: Open-Meteo")


if __name__ == "__main__":
    if sys.platform == "win32":
        try:  # makes Windows show our icon on the taskbar instead of Python's
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "weathernow.desktop.app")
        except Exception:  # noqa: BLE001
            pass
    WeatherApp().mainloop()
