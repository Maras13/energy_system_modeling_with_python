"""Data for the expansion-planning module: costs from PyPSA's technology-data, and a year of hourly
demand, solar and wind for a Croatia-sized system.

The costs are not copied into this repository: technology-data is published under GPL-3.0 (and its
sources under their own terms), while this course is MIT-licensed. load_costs() downloads one pinned
release on first use and keeps it in a local, git-ignored cache. Source:
https://github.com/PyPSA/technology-data (release TECHDATA_VERSION, file outputs/costs_<year>.csv).
"""
import sys
from pathlib import Path
from urllib.request import urlretrieve

import numpy as np
import pandas as pd

TECHDATA_VERSION = "v0.16.0"
CACHE = Path(__file__).resolve().parent / ".cache"
FUEL_OF = {"CCGT": "gas", "OCGT": "gas", "coal": "coal", "lignite": "lignite", "oil": "oil"}


def load_costs(year: int = 2030) -> pd.DataFrame:
    """technology-data's cost table for one year, as published (downloaded once, then read from the cache)."""
    path = CACHE / f"technology-data_{TECHDATA_VERSION}_costs_{year}.csv"
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        url = f"https://raw.githubusercontent.com/PyPSA/technology-data/{TECHDATA_VERSION}/outputs/costs_{year}.csv"
        urlretrieve(url, path)
    return pd.read_csv(path)


def tech_parameters(costs: pd.DataFrame, technologies, currency_year: int = 2025) -> pd.DataFrame:
    """One row per technology: investment (EUR/kW), FOM (% of investment per year), VOM (EUR/MWh), efficiency,
    lifetime (years), fuel (EUR/MWh of fuel) and CO2 intensity (t per MWh of fuel).
    Raises if a monetary value (investment, VOM, fuel) is not in the requested currency year."""
    def value(tech, parameter, monetary=False):
        row = costs[(costs.technology == tech) & (costs.parameter == parameter)]
        if not len(row):
            return float("nan")
        if monetary and row.currency_year.iloc[0] != currency_year:
            raise ValueError(f"{tech} {parameter}: in {row.currency_year.iloc[0]} EUR, not {currency_year} EUR - convert it first")
        return float(row.value.iloc[0])

    rows = {}
    for tech in technologies:
        fuel_source = FUEL_OF.get(tech, tech)
        rows[tech] = {"investment_EUR_per_kW": value(tech, "investment", monetary=True),
                      "FOM_pct": value(tech, "FOM"),
                      "VOM_EUR_per_MWh": value(tech, "VOM", monetary=True),
                      "efficiency": value(tech, "efficiency"),
                      "lifetime_years": value(tech, "lifetime"),
                      "fuel_EUR_per_MWh_fuel": value(fuel_source, "fuel", monetary=True),
                      "CO2_t_per_MWh_fuel": value(fuel_source, "CO2 intensity")}
    return pd.DataFrame(rows).T.fillna({"VOM_EUR_per_MWh": 0.0, "fuel_EUR_per_MWh_fuel": 0.0, "CO2_t_per_MWh_fuel": 0.0})


def hourly_data(year: int = 2025, solar_seed: int = 3, wind_seed: int = 5) -> pd.DataFrame:
    """One year of hourly data, in CET (UTC+1, no daylight saving): demand (MW) and the capacity factors
    (available output per MW installed, 0-1) of a solar park near Split and of a wind fleet.

    The profiles are synthetic but built from physics, so every lesson knows exactly how they were made:
    - demand: the forecasting module's synthetic Croatian demand (06_energy_forecasting/forecast_data.py);
    - solar: pvlib's clear-sky irradiance at Split (43.51 N, 16.44 E) on a 30-degree south-facing panel,
      times a daily clearness factor that persists for a few days (clearer in summer), times 0.86 for
      system losses;
    - wind: an hourly wind speed with a Weibull distribution (shape 2, stronger in winter) that persists
      for about a day, through a generic power curve (cut-in 3 m/s, rated 12 m/s, cut-out 25 m/s), times
      0.92 for availability and wake losses.
    The seeds choose the weather: change them to get another weather year with the same climate.
    """
    import pvlib
    from scipy.stats import norm, weibull_min

    forecasting = Path(__file__).resolve().parent.parent / "06_energy_forecasting"
    sys.path.insert(0, str(forecasting))
    from forecast_data import load_data

    if not 2023 <= year <= 2025:
        raise ValueError("the forecasting module's demand covers 2023-2025")
    idx = pd.date_range(f"{year}-01-01", f"{year}-12-31 23:00", freq="h")
    demand = load_data().loc[str(year), "demand"].to_numpy()

    # Solar: irradiance at the middle of each hour, on the tilted panel.
    site = pvlib.location.Location(43.51, 16.44, tz="Etc/GMT-1", altitude=50)
    mid = (idx + pd.Timedelta("30min")).tz_localize("Etc/GMT-1")
    clear, sun = site.get_clearsky(mid, model="ineichen"), site.get_solarposition(mid)
    rng = np.random.default_rng(solar_seed)
    days = len(idx) // 24
    shocks, cloud = rng.normal(0, 1, days), np.zeros(days)
    for d in range(1, days):
        cloud[d] = 0.6 * cloud[d - 1] + 0.8 * shocks[d]
    clearness = np.clip(0.80 + 0.12 * np.cos(2 * np.pi * (np.arange(days) - 196) / 365) + 0.18 * cloud, 0.15, 1.0)
    ghi = clear["ghi"].fillna(0).to_numpy() * np.repeat(clearness, 24)
    split = pvlib.irradiance.erbs(ghi, sun["zenith"].to_numpy(), mid)
    poa = pvlib.irradiance.get_total_irradiance(30, 180, sun["apparent_zenith"].to_numpy(), sun["azimuth"].to_numpy(),
                                                split["dni"], ghi, split["dhi"])["poa_global"]
    solar = np.clip(np.nan_to_num(np.asarray(poa, dtype=float)) / 1000 * 0.86, 0, 1)

    # Wind: a persistent standard-normal series, mapped onto a Weibull distribution hour by hour.
    rng = np.random.default_rng(wind_seed)
    x, z, phi = np.zeros(len(idx)), rng.normal(0, 1, len(idx)), 0.96
    for t in range(1, len(idx)):
        x[t] = phi * x[t - 1] + np.sqrt(1 - phi ** 2) * z[t]
    doy, hour = idx.dayofyear.to_numpy(), idx.hour.to_numpy()
    scale = 7.3 * (1 + 0.15 * np.cos(2 * np.pi * (doy - 15) / 365)) * (1 + 0.04 * np.sin(2 * np.pi * (hour - 9) / 24))
    speed = weibull_min.ppf(norm.cdf(x), 2.0, scale=scale)
    power = np.clip((speed ** 3 - 3.0 ** 3) / (12.0 ** 3 - 3.0 ** 3), 0, 1)
    power[speed > 25.0] = 0.0
    wind = 0.92 * power

    return pd.DataFrame({"demand_MW": demand, "solar_cf": solar, "onwind_cf": wind}, index=idx).rename_axis("snapshot")
