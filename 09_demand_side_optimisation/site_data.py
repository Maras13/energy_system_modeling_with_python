"""Shared data for Module 09 (demand-side energy optimisation).

Everything here is synthetic and generated locally, so every lesson runs offline and can check its
results against how the data were made. The outdoor temperature is the course's synthetic Croatian
temperature from the forecasting module (06_energy_forecasting/forecast_data.py): hourly, 2023-2025,
with a yearly and daily cycle and weather that persists for days. It is shaped like a lowland Croatian
climate (mean about 13 deg C, a few frosty days a year), not measured.
"""
import sys
from pathlib import Path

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
