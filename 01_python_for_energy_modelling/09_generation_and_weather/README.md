# M1.4 · From weather to power

How wind speed and sunshine become megawatts: the physics of wind turbines and solar panels, checked
against independent methods, and fed into PyPSA as availability profiles.

**Weeks** 1–3 · **Module** [01 · Python for energy modelling](../)

| Notebook | What you learn |
|---|---|
| [`01_weather_to_power.ipynb`](01_weather_to_power.ipynb) · [exercise](exercise/01_weather_to_power.ipynb) | Capacity factors, the wind cube law, hub height and power curves, Weibull statistics, solar position checked against pvlib, clear-sky PV, real hourly weather from Open-Meteo |

In the exercise you build the full weather → `p_max_pu` pipeline for PyPSA and test it offline. Answer key:
`exercise/solutions/`.

## Data

[Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api) (ERA5
reanalysis), free for non-commercial use under CC BY 4.0; credit it in your projects. It needs an
internet connection; without one, those cells are skipped. Watch the units: wind speed defaults to km/h
(request `wind_speed_unit=ms`), and `shortwave_radiation` is the mean of the preceding hour.

The turbine power curve is generic, and the solar output assumes horizontal panels.

Setup: `pip install -r requirements.txt` from the repo root.
