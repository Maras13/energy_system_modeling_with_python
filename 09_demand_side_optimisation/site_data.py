"""Shared data for Module 09 (demand-side energy optimisation).

Everything here is synthetic and generated locally, so every lesson runs offline and can check its
results against how the data were made. The outdoor temperature is the course's synthetic Croatian
temperature from the forecasting module (06_energy_forecasting/forecast_data.py): hourly, 2023-2025,
with a yearly and daily cycle and weather that persists for days. It is shaped like a lowland Croatian
climate (mean about 13 deg C, a few frosty days a year), not measured.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "06_energy_forecasting"))
from forecast_data import load_data  # noqa: E402

# Physical constants used across the module
WATER_HEAT_CAPACITY = 4.186    # kJ per kg and K
AIR_HEAT_CAPACITY = 0.34       # Wh per m3 and K (volumetric, at room conditions)
KELVIN = 273.15                # add to deg C to get K


def temperature(year: int = 2024) -> pd.Series:
    """Hourly outdoor temperature (deg C) for one year (2023, 2024 or 2025)."""
    if year not in (2023, 2024, 2025):
        raise ValueError("synthetic temperature exists for 2023-2025 only")
    t = load_data()["temperature"]
    return t[t.index.year == year].rename("outdoor temperature (deg C)")


# ---------------------------------------------------------------------------------------------------
# Lesson 2: smart-meter data of a school (synthetic, with a known efficiency measure)
# ---------------------------------------------------------------------------------------------------
SCHOOL = {"floor area (m2)": 5000, "pupils": 600}
MEASURE_DATE = pd.Timestamp("2025-02-24")     # LED lighting and new building-control schedules from this day


def school_calendar(index: pd.DatetimeIndex) -> pd.Series:
    """True on school days: weekdays that are not public holidays or school holidays (simplified Croatian
    school year: summer break from 21 June to 6 September, winter break from 23 December to 10 January)."""
    from forecast_data import HOLIDAYS
    day = index.normalize()
    md = index.month * 100 + index.day
    summer = (md >= 621) & (md <= 906)
    winter = (md >= 1223) | (md <= 110)
    return pd.Series((index.dayofweek < 5) & ~np.isin(day, HOLIDAYS) & ~summer & ~winter, index=index)


def school_meters(measures: bool = True, seed: int = 50) -> pd.DataFrame:
    """Hourly electricity (kW) and gas (kWh in the hour) of a 5,000 m2 school, 2023-2025, and the outdoor
    temperature. With measures=True, LED lighting and corrected control schedules cut the night base load
    and the lighting load from MEASURE_DATE on; measures=False returns what the school would have used
    without them (the counterfactual, known here only because the data are synthetic)."""
    rng = np.random.default_rng(seed)
    t = load_data()["temperature"]
    idx = t.index
    school_day = school_calendar(idx).to_numpy()
    hour = idx.hour.to_numpy()
    occupied = school_day & (hour >= 7) & (hour < 16)

    after = (idx >= MEASURE_DATE) if measures else np.zeros(len(idx), bool)
    base = np.where(after, 11.0, 18.0)                                 # kW: servers, fridges, standby, lights left on
    lighting_and_equipment = np.where(after, 37.0, 45.0)              # kW in occupied hours
    cooling = 3.0 * np.clip(t.to_numpy() - 24, 0, None) * occupied    # kW, split units in offices and the library
    noise = rng.normal(0, 2.0, len(idx))
    electricity = np.clip(base + lighting_and_equipment * occupied + cooling + noise, 0, None)

    daily_mean = t.resample("D").transform("mean").to_numpy()
    heating_day = daily_mean <= 15
    setback = np.where(school_day, 1.0, 0.6)                          # lower set point on days without school
    heat_per_hour = 250.0 / 24 * np.clip(18 - daily_mean, 0, None) * heating_day * setback   # kWh of gas
    hot_water = np.where(occupied, 15.0, 1.0)                         # kWh of gas: kitchen and showers
    gas = np.clip(heat_per_hour + hot_water + rng.normal(0, 3.0, len(idx)), 0, None)
    return pd.DataFrame({"electricity (kW)": electricity, "gas (kWh)": gas,
                         "temperature (deg C)": t.to_numpy(), "school day": school_day}, index=idx)
