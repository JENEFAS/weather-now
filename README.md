<p align="center">
  <img src="weather_icon.png" alt="Weather Now logo" width="128">
</p>

<h1 align="center">Weather Now</h1>

<p align="center">
  A desktop weather app built with Python and Tkinter.<br>
  Live conditions, a 5-day forecast, and a background that changes with the weather.
</p>

<p align="center">
  <img src="screenshots/app.png" alt="Weather Now screenshot" width="560">
</p>

## Features

- **Search any city in the world** using the free [Open-Meteo](https://open-meteo.com/) geocoding and forecast APIs. No API key or account needed.
- **Current conditions:** temperature, "feels like", humidity, wind speed, and sunset time.
- **5-day forecast** with daily high and low and chance of rain.
- **Celsius / Fahrenheit toggle** that also switches wind speed between km/h and mph.
- **Dynamic theme:** the window colour changes with the weather (clear, cloudy, rain, snow, storm, fog) and between day and night.
- **Hand-drawn weather icons** made with Tkinter canvas shapes, so there are no image assets or emoji fonts to depend on.
- **Responsive UI:** network calls run in a background thread, so the window never freezes.
- **Friendly error handling** for unknown cities, no internet connection, and timeouts.
- **Single-file app:** the logo is embedded in the source, so the window and taskbar icon work without extra files.

## Getting Started

### Option 1: Download the app (Windows)

Grab `Weather Now.exe` from the [Releases](../../releases) page and run it. No Python needed.

### Option 2: Run from source

Requires Python 3.9 or newer.

```bash
git clone https://github.com/<your-username>/<repo-name>.git
cd <repo-name>
pip install -r requirements.txt
python weather_gui.py
```

Tkinter ships with the standard Python installer on Windows and macOS. On some Linux distros, install it with `sudo apt install python3-tk`.

## Build the executable

```bash
pip install pyinstaller
python -m PyInstaller --onefile --windowed --name "Weather Now" --icon weather_icon.ico weather_gui.py
```

The result is `dist/Weather Now.exe`.

## How it works

1. The city name is sent to the Open-Meteo geocoding API, which returns coordinates.
2. Those coordinates are sent to the forecast API for current conditions and 5 days of daily data.
3. The WMO weather code in the response is mapped to a description, an icon, and a colour theme.
4. Requests run in a worker thread and hand results back to the UI through a `queue.Queue`, which the Tkinter main loop polls. This keeps all widget updates on the main thread.

## Tech Stack

- **Python 3**
- **Tkinter** for the GUI
- **requests** for HTTP
- **Open-Meteo API** for weather data
- **PyInstaller** for packaging into a standalone `.exe`

## Project Structure

```
.
├── weather_gui.py      # The whole app (logo embedded)
├── weather_icon.ico    # Icon for the .exe
├── weather_icon.png    # Logo used in this README
├── requirements.txt
├── screenshots/
│   └── app.png
└── README.md
```

## Possible improvements

- Hourly forecast view
- Remember the last searched city
- City suggestions while typing
- Auto-detect location

## Credits

Weather data by [Open-Meteo](https://open-meteo.com/) (free for non-commercial use).

## License

MIT. See `LICENSE`.
