"""Cost data for the expansion-planning module, from PyPSA's technology-data.

The costs are not copied into this repository: technology-data is published under GPL-3.0 (and its
sources under their own terms), while this course is MIT-licensed. load_costs() downloads one pinned
release on first use and keeps it in a local, git-ignored cache. Source:
https://github.com/PyPSA/technology-data (release TECHDATA_VERSION, file outputs/costs_<year>.csv).
"""
from pathlib import Path
from urllib.request import urlretrieve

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
