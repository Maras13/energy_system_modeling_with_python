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


# ---------------------------------------------------------------------------------------------------
# Lesson 3: a house, its weather and its electricity prices (synthetic)
# ---------------------------------------------------------------------------------------------------
# The renovated house of lesson 1's exercise: 80 m2 on one floor, brick walls and a concrete roof (a
# "heavy" building in EN ISO 13790, 260 kJ per m2 and K), 10 m2 of its 20 m2 of windows facing south.
HOUSE = {"floor area (m2)": 80, "H (kW/K)": 0.169, "C (kWh/K)": 260 * 80 / 3600,
         "south windows (m2)": 10, "g-value": 0.5, "frame and shading factor": 0.7,
         "internal gains (kW)": 0.3, "heat pump (kW of heat)": 4.0, "supply temperature (deg C)": 35}

# Two-rate tariff in the shape of the Croatian "plavi" (blue) model: a higher rate from 7:00 to 21:00 in
# winter time (8:00 to 22:00 in summer time) and a lower rate at night. The energy part of HEP's rates is
# about 2:1; these all-in prices (energy, network, fees and VAT) are illustrative.
TWO_RATE = {"day (EUR/kWh)": 0.16, "night (EUR/kWh)": 0.08}


def heat_pump_cop(t_out, t_supply: float = 35.0, carnot_share: float = 0.45):
    """Heat pump COP from outdoor and supply temperatures (deg C), as a share of the Carnot COP (lesson 1)."""
    t_hot, t_cold = t_supply + KELVIN, np.asarray(t_out, float) + KELVIN
    return carnot_share * t_hot / (t_hot - t_cold)


def house_weather(year: int = 2024) -> pd.DataFrame:
    """Hourly weather and prices for the house: outdoor temperature (deg C), solar irradiance (W/m2) and the
    day-ahead electricity price (EUR/MWh). The irradiance comes from the course's synthetic solar fleet
    (forecast_data.solar_data): 1,000 W/m2 times the fleet's output per MW installed, a rough stand-in for
    the sun on a south window. The price is forecast_data.market_price of demand minus solar."""
    from forecast_data import market_price, solar_data
    data = load_data()
    solar = solar_data(data)
    price = market_price(data["demand"] - solar["solar"])
    df = pd.DataFrame({"outdoor temperature (deg C)": data["temperature"],
                       "solar irradiance (W/m2)": 1000 * solar["solar"] / 1500,
                       "day-ahead price (EUR/MWh)": price})
    return df[df.index.year == year]


def two_rate_tariff(index: pd.DatetimeIndex) -> pd.Series:
    """Price (EUR/kWh) of TWO_RATE in every hour of the index (local time, winter or summer time)."""
    summer_time = (index.month > 3) & (index.month < 11)            # simplified: April to October
    start = np.where(summer_time, 8, 7)
    day = (index.hour >= start) & (index.hour < start + 14)
    return pd.Series(np.where(day, TWO_RATE["day (EUR/kWh)"], TWO_RATE["night (EUR/kWh)"]), index=index,
                     name="tariff (EUR/kWh)")


# ---------------------------------------------------------------------------------------------------
# Lesson 4: a food factory's compressed-air system and process streams (synthetic)
# ---------------------------------------------------------------------------------------------------
# One 90 kW screw compressor with load/unload control: it delivers 15 m3/min of free air when loaded and
# draws 30 % of its full power when it runs unloaded (motor turning, no air delivered).
COMPRESSOR = {"rated power (kW)": 90.0, "free air delivery (m3/min)": 15.0, "unloaded power share": 0.30,
              "pressure (bar g)": 7.0}
FACTORY_PRICE = {"electricity (EUR/kWh)": 0.13, "gas (EUR/kWh)": 0.05}   # illustrative industrial prices
LEAKS_M3_MIN = 3.0                    # leaks in the synthetic data (unknown to the learner until they find it)


def factory_shifts(index: pd.DatetimeIndex) -> pd.Series:
    """True in production hours: two shifts, 6:00 to 22:00, Monday to Friday, except public holidays and
    a two-week summer stop (1 to 14 August)."""
    from forecast_data import HOLIDAYS
    hour, day = index.hour, index.normalize()
    summer_stop = (index.month == 8) & (index.day <= 14)
    return pd.Series((index.dayofweek < 5) & (hour >= 6) & (hour < 22) & ~np.isin(day, HOLIDAYS) & ~summer_stop,
                     index=index)


def compressor_meter(leaks: float = LEAKS_M3_MIN, seed: int = 60) -> pd.DataFrame:
    """Hourly electricity (kW, the hour's average) of the factory's compressor in 2024, and whether the factory
    was producing. Production uses about 8 m3/min of air when running, with random variation; leaks add
    `leaks` m3/min in every hour, whether the factory works or not. The compressor runs all year."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-01-01", "2024-12-31 23:00", freq="h")
    producing = factory_shifts(idx).to_numpy()
    production_air = np.where(producing, np.clip(rng.normal(8.0, 1.2, len(idx)), 4, 11), 0.0)
    demand = production_air + leaks
    loaded = np.clip(demand / COMPRESSOR["free air delivery (m3/min)"], 0, 1)
    p = COMPRESSOR["rated power (kW)"]
    power = loaded * p + (1 - loaded) * COMPRESSOR["unloaded power share"] * p + rng.normal(0, 0.8, len(idx))
    return pd.DataFrame({"electricity (kW)": power, "production": producing}, index=idx)


# Process streams for heat integration (pinch analysis): supply and target temperatures (deg C) and heat
# capacity flow rates CP (kW/K, mass flow times specific heat). Hot streams must be cooled, cold streams heated.
STREAMS = pd.DataFrame(
    {"type": ["hot", "hot", "cold", "cold"],
     "supply (deg C)": [150.0, 90.0, 20.0, 60.0],
     "target (deg C)": [40.0, 30.0, 120.0, 100.0],
     "CP (kW/K)": [2.0, 4.0, 2.5, 3.0]},
    index=["cooked product", "wash water", "product preheat", "cleaning water"])


# ---------------------------------------------------------------------------------------------------
# Lesson 5: the house of lesson 3 as an energy site - loads and rooftop solar (synthetic)
# ---------------------------------------------------------------------------------------------------
EXPORT_PRICE = 0.05          # EUR/kWh paid for electricity fed into the grid (illustrative)


def space_heat_demand(year: int = 2024, set_point: float = 21.0) -> pd.Series:
    """Hourly space-heating demand (kW of heat) of the lesson 3 house with a thermostat at `set_point`:
    the one-node RC model with sun and internal gains, heating only, no limit on heating power."""
    w = house_weather(year)
    gains = (HOUSE["south windows (m2)"] * HOUSE["g-value"] * HOUSE["frame and shading factor"]
             * w["solar irradiance (W/m2)"].to_numpy() / 1000 + HOUSE["internal gains (kW)"])
    h, c = HOUSE["H (kW/K)"], HOUSE["C (kWh/K)"]
    t_in, heat = set_point, np.zeros(len(w))
    for i, (to, g) in enumerate(zip(w["outdoor temperature (deg C)"].to_numpy(), gains)):
        free = t_in + (g - h * (t_in - to)) / c
        heat[i] = max(c * (set_point - free), 0.0)
        t_in = free + heat[i] / c
    return pd.Series(heat, index=w.index, name="space heat (kW)")


def house_loads(year: int = 2024, seed: int = 70) -> pd.DataFrame:
    """Hourly loads of the house and its rooftop solar resource:
    - appliances (kW): lights, cooking, fridge, washing; about 3,000 kWh a year with morning and evening peaks;
    - space heat (kW of heat): from space_heat_demand();
    - hot water (kW of heat): four people, about 8 kWh of heat a day, mostly in the morning and evening;
    - solar per kWp (kW per kW of panels): the course's synthetic solar fleet (forecast_data.solar_data)
      per MW installed, about 1,270 kWh per kWp a year; and its day-ahead forecast;
    - outdoor temperature (deg C)."""
    from forecast_data import solar_data
    rng = np.random.default_rng(seed)
    w = house_weather(year)
    idx = w.index
    hour = idx.hour.to_numpy()
    shape = (0.19 + 0.32 * np.exp(-((hour - 7.5) / 1.5) ** 2) + 0.69 * np.exp(-((hour - 19.5) / 2.0) ** 2))
    weekend = np.where(idx.dayofweek >= 5, 1.15, 1.0)
    appliances = np.clip(shape * weekend * (1 + rng.normal(0, 0.25, len(idx))), 0.05, None)
    water_shape = np.exp(-((hour - 7) / 1.0) ** 2) + 1.2 * np.exp(-((hour - 20) / 1.5) ** 2)
    hot_water = 8.0 * water_shape / water_shape.reshape(-1, 24)[0].sum() * (1 + rng.normal(0, 0.2, len(idx)))
    solar = solar_data(load_data())
    solar = solar[solar.index.year == year] / 1500
    return pd.DataFrame({"appliances (kW)": appliances, "space heat (kW)": space_heat_demand(year).to_numpy(),
                         "hot water (kW)": np.clip(hot_water, 0, None),
                         "solar per kWp": solar["solar"].to_numpy(),
                         "solar forecast per kWp": solar["solar_forecast"].to_numpy(),
                         "outdoor temperature (deg C)": w["outdoor temperature (deg C)"].to_numpy()}, index=idx)


# ---------------------------------------------------------------------------------------------------
# Lesson 6: a data centre and a district heating network next to it (synthetic)
# ---------------------------------------------------------------------------------------------------
DATA_CENTRE = {"IT capacity (MW)": 1.0, "UPS efficiency": 0.95, "lighting and offices (MW)": 0.02}
GRID_FEES = 40.0             # EUR/MWh added to the day-ahead price for network charges and fees (illustrative)


def datacentre_data(year: int = 2024, seed: int = 80) -> pd.DataFrame:
    """Hourly IT load (MW) of a 1 MW data centre, the outdoor temperature (deg C), the electricity price it
    pays (day-ahead price plus GRID_FEES, EUR/MWh) and the heat demand of a small district heating network
    next door (MW): space heating that follows the degree hours, plus a hot-water base of 0.25 MW.
    The IT load runs at about 70 % at night and 80 % in the afternoon, with random variation."""
    rng = np.random.default_rng(seed)
    w = house_weather(year)
    idx = w.index
    hour = idx.hour.to_numpy()
    utilisation = 0.75 + 0.05 * np.sin(2 * np.pi * (hour - 9) / 24) + rng.normal(0, 0.02, len(idx))
    t_out = w["outdoor temperature (deg C)"].to_numpy()
    daily_mean = w["outdoor temperature (deg C)"].resample("D").transform("mean").to_numpy()
    heating = 0.12 * np.clip(16 - t_out, 0, None) * (daily_mean <= 15)
    dh_demand = 0.25 + heating * (1 + 0.15 * np.cos(2 * np.pi * (hour - 7) / 24))
    return pd.DataFrame({"IT load (MW)": DATA_CENTRE["IT capacity (MW)"] * np.clip(utilisation, 0, 1),
                         "outdoor temperature (deg C)": t_out,
                         "electricity price (EUR/MWh)": w["day-ahead price (EUR/MWh)"].to_numpy() + GRID_FEES,
                         "district heat demand (MW)": dh_demand}, index=idx)


# ---------------------------------------------------------------------------------------------------
# Lesson 7: the factory's electricity load and business tariff (synthetic)
# ---------------------------------------------------------------------------------------------------
# Business tariff in the shape of a two-rate energy price plus a charge on the month's highest hourly import
# (network operators bill business customers for their peak power). All values are illustrative.
BUSINESS_TARIFF = {"day (EUR/kWh)": 0.11, "night (EUR/kWh)": 0.07, "peak charge (EUR/kW per month)": 9.0,
                   "export (EUR/kWh)": 0.05}


def factory_load(year: int = 2024, seed: int = 90) -> pd.DataFrame:
    """Hourly electricity demand (kW) of the lesson 4 food factory as a whole, its solar resource per kWp and
    the business tariff in every hour: about 450 kW in the two production shifts (6:00-22:00 on working days),
    with a midday bump from cooling, and about 130 kW at night, at weekends and in the August stop."""
    from forecast_data import solar_data
    rng = np.random.default_rng(seed)
    w = house_weather(year)
    idx = w.index
    producing = factory_shifts(idx).to_numpy()
    hour = idx.hour.to_numpy()
    cooling = 4.0 * np.clip(w["outdoor temperature (deg C)"].to_numpy() - 18, 0, None)
    load = np.where(producing, 420 + 40 * np.exp(-((hour - 13) / 3.0) ** 2), 130) + cooling
    load = load * (1 + rng.normal(0, 0.05, len(idx)))
    solar = solar_data(load_data())
    solar = solar[solar.index.year == year]["solar"].to_numpy() / 1500
    summer_time = (idx.month > 3) & (idx.month < 11)
    start = np.where(summer_time, 8, 7)
    day = (hour >= start) & (hour < start + 14)
    price = np.where(day, BUSINESS_TARIFF["day (EUR/kWh)"], BUSINESS_TARIFF["night (EUR/kWh)"])
    return pd.DataFrame({"load (kW)": load, "solar per kWp": solar, "energy price (EUR/kWh)": price,
                         "production": producing}, index=idx)


# ---------------------------------------------------------------------------------------------------
# Lesson 8: the factory's gas use (synthetic)
# ---------------------------------------------------------------------------------------------------
def factory_gas(year: int = 2024, seed: int = 100) -> pd.DataFrame:
    """Hourly gas use (kWh in the hour) of the lesson 4 food factory, split by use: the steam boiler (about
    550 kW of gas in production hours and 60 kW to keep the boiler and pipes hot otherwise) and space heating
    of the halls and offices (about 20 kW per K below 15 deg C daily mean, on heating days only)."""
    rng = np.random.default_rng(seed)
    w = house_weather(year)
    idx = w.index
    producing = factory_shifts(idx).to_numpy()
    steam = np.where(producing, 550.0, 60.0) * (1 + rng.normal(0, 0.05, len(idx)))
    daily_mean = w["outdoor temperature (deg C)"].resample("D").transform("mean").to_numpy()
    heating = 20.0 * np.clip(15 - daily_mean, 0, None)
    return pd.DataFrame({"steam boiler (kWh)": np.clip(steam, 0, None), "space heating (kWh)": heating,
                         "production": producing}, index=idx)
