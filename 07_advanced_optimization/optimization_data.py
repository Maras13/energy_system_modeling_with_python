"""Shared data and the expansion model for Module 07 (advanced optimization).

The costs come from PyPSA's technology-data through Module 05's ``expansion_data.py`` (downloaded once and
cached in ``05_system_expansions/.cache/``; GPL-3.0, not copied into this repository). The hourly profiles are
Module 05's synthetic Croatian demand, solar and wind; the seeds choose the weather year.

``build()`` is Module 05 lesson 6's two-stage expansion model: one set of capacities (first stage) and one
year of dispatch per scenario (second stage), in steps of K hours (or of lengths "dt"), with an optional fixed plan.
``five_bus_network()`` is Module 05 lesson 4's five-bus Croatian network in PyPSA.
"""
import sys
from pathlib import Path

import linopy
import numpy as np
import pandas as pd
import pypsa
import xarray as xr

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "05_system_expansions"))
from expansion_data import hourly_data, load_costs, tech_parameters  # noqa: E402

GEN = ["solar-utility", "onwind", "CCGT", "OCGT", "nuclear"]
KINDS = GEN + ["battery inverter", "battery storage"]
GAS = ["CCGT", "OCGT"]


def crf(r: float, n: float) -> float:
    """Capital recovery factor: the annuity per unit of investment at rate r over n years."""
    return r / (1 - (1 + r) ** -n)


def tech_table(year: int = 2030, wacc: float = 0.07) -> pd.DataFrame:
    """Per technology: fixed cost (EUR per MW or MWh and year), VOM, fuel and CO2 per MWh of electricity, efficiency."""
    p = tech_parameters(load_costs(year), KINDS)
    p["FOM_pct"] = p.FOM_pct.fillna(0.0)
    eff = p.efficiency.fillna(1.0)
    return pd.DataFrame({"fixed": p.investment_EUR_per_kW * 1000 * (p.lifetime_years.apply(lambda n: crf(wacc, n)) + p.FOM_pct / 100),
                         "vom": p.VOM_EUR_per_MWh, "fuel": p.fuel_EUR_per_MWh_fuel.fillna(0.0) / eff,
                         "co2": p.CO2_t_per_MWh_fuel.fillna(0.0) / eff, "eff": eff})


def weather(K: int = 3, solar_seed: int = 3, wind_seed: int = 5) -> tuple[pd.DataFrame, pd.Series]:
    """Capacity factors and demand (MW) in steps of K hours for one weather year (default: the lessons' year)."""
    d = hourly_data(2025, solar_seed=solar_seed, wind_seed=wind_seed)
    agg = lambda s: s.groupby(np.arange(len(s)) // K).mean()
    cf = pd.DataFrame({"solar-utility": agg(d.solar_cf), "onwind": agg(d.onwind_cf), "CCGT": 1.0, "OCGT": 1.0, "nuclear": 1.0})
    return cf, agg(d.demand_MW)


def marginal_cost(tech: pd.DataFrame, gas: float = 1.0, co2: float = 80.0) -> pd.Series:
    """EUR/MWh of electricity per generator: VOM + fuel (gas scaled by `gas`) + CO2 at `co2` EUR/t."""
    scale = pd.Series({k: gas if k in GAS else 1.0 for k in GEN})
    return tech.vom[GEN] + scale * tech.fuel[GEN] + co2 * tech.co2[GEN]


def build(scenarios: dict, tech: pd.DataFrame, K: int, fixed: pd.Series | None = None, voll: float = 4000.0,
          battery: bool = True) -> linopy.Model:
    """Two-stage expansion LP. Each scenario is a dict with "cf" (capacity factors), "demand" (MW, K-hour steps),
    "mc" (EUR/MWh per generator) and "p" (probability, or any weight such as a number of days), and optionally
    "dt", the length of each step in hours when the steps are not all K hours long (the storage is cyclic within
    each scenario). Capacities "P", "P_bat" (MW) and "E_bat" (MWh) are shared; each scenario s has its own dispatch
    "g s", "shed s", battery "charge s", "discharge s", "soc s" and a constraint "balance s" whose dual is
    p_s * K * price (p_s * dt * price with "dt"). fixed: capacities to impose (index: GEN, "P_bat", "E_bat")."""
    tech_idx = pd.Index(GEN, name="tech")
    lower = pd.Series(0.0, index=GEN + ["P_bat", "E_bat"])
    upper = pd.Series(np.inf, index=lower.index)
    if fixed is not None:
        lower[fixed.index], upper[fixed.index] = fixed, fixed
    m = linopy.Model()
    P = m.add_variables(lower=xr.DataArray(lower[GEN].to_numpy(), coords=[tech_idx]),
                        upper=xr.DataArray(upper[GEN].to_numpy(), coords=[tech_idx]), name="P")
    cost = (xr.DataArray(tech.fixed[GEN].to_numpy(), coords=[tech_idx]) * P).sum()
    eta = tech.eff["battery inverter"]
    if battery:
        P_bat = m.add_variables(lower=lower.P_bat, upper=upper.P_bat, name="P_bat")
        E_bat = m.add_variables(lower=lower.E_bat, upper=upper.E_bat, name="E_bat")
        cost = cost + tech.fixed["battery inverter"] * P_bat + tech.fixed["battery storage"] * E_bat
    for s, sc in scenarios.items():
        snap = pd.Index(range(len(sc["demand"])), name="snapshot")
        w = K if sc.get("dt") is None else xr.DataArray(np.asarray(sc["dt"], dtype=float), coords=[snap])
        g = m.add_variables(lower=0, coords=[snap, tech_idx], name=f"g {s}")
        shed = m.add_variables(lower=0, coords=[snap], name=f"shed {s}")
        m.add_constraints(g - xr.DataArray(sc["cf"][GEN].to_numpy(), coords=[snap, tech_idx]) * P <= 0, name=f"availability {s}")
        supply = g.sum("tech") + shed
        if battery:
            ch = m.add_variables(lower=0, coords=[snap], name=f"charge {s}")
            dis = m.add_variables(lower=0, coords=[snap], name=f"discharge {s}")
            soc = m.add_variables(lower=0, coords=[snap], name=f"soc {s}")
            m.add_constraints(ch - P_bat <= 0, name=f"charge_max {s}")
            m.add_constraints(dis - P_bat <= 0, name=f"discharge_max {s}")
            m.add_constraints(soc - E_bat <= 0, name=f"energy_max {s}")
            m.add_constraints(soc - soc.roll(snapshot=1) - w * eta * ch + (w / eta) * dis == 0, name=f"soc_balance {s}")
            supply = supply + dis - ch
        m.add_constraints(supply == xr.DataArray(np.asarray(sc["demand"], dtype=float), coords=[snap]), name=f"balance {s}")
        mc = xr.DataArray(sc["mc"][GEN].to_numpy(), coords=[tech_idx])
        if sc.get("dt") is None:
            cost = cost + sc["p"] * K * ((mc * g).sum() + voll * shed.sum())
        else:
            cost = cost + sc["p"] * ((w * (mc * g).sum("tech")).sum() + voll * (w * shed).sum())
    m.add_objective(cost)
    return m


def solve(m: linopy.Model) -> linopy.Model:
    m.solve(solver_name="highs", output_flag=False, progress=False)
    return m


def capacities(m: linopy.Model) -> pd.Series:
    """First-stage decisions: MW per generator, battery MW and MWh."""
    out = m.variables["P"].solution.to_series()
    if "P_bat" in m.variables:
        out["P_bat"], out["E_bat"] = float(m.variables["P_bat"].solution), float(m.variables["E_bat"].solution)
    return out


# ---- Module 05 lesson 4's five-bus Croatian network, for spatial reduction ----
BUSES = ["Zagreb", "Rijeka", "Split", "Osijek", "Velebit"]
LINES = pd.DataFrame([("Zagreb", "Rijeka", 130), ("Rijeka", "Velebit", 110), ("Velebit", "Split", 160),
                      ("Zagreb", "Split", 320), ("Zagreb", "Osijek", 250), ("Osijek", "Split", 330)],
                     columns=["bus0", "bus1", "km"])
LINES.index = pd.Index([f"{a}-{b}" for a, b in zip(LINES.bus0, LINES.bus1)], name="line")
LINES["x_ohm"] = 0.32 * LINES.km                                   # 400 kV overhead line, Module 04
DEMAND_SHARE = pd.Series({"Zagreb": 900, "Rijeka": 300, "Split": 450, "Osijek": 250, "Velebit": 0})[BUSES] / 1900
SOLAR_YIELD = pd.Series({"Split": 1.0, "Rijeka": 0.9, "Zagreb": 0.85, "Osijek": 0.85})   # relative to Split
XY = {"Zagreb": (15.98, 45.81), "Rijeka": (14.44, 45.33), "Split": (16.44, 43.51), "Osijek": (18.69, 45.55),
      "Velebit": (15.25, 44.60)}                                   # rough longitude and latitude


def five_bus_network(K: int = 3, existing_MW: float = 400.0, wacc: float = 0.07, voll: float = 4000.0) -> pypsa.Network:
    """Module 05 lesson 4's network in PyPSA: candidate plants at five buses, six extendable lines with existing_MW
    each (the objective includes their cost; lesson 4 subtracts it), K-hour steps of the lessons' weather year."""
    tech = tech_table(2030, wacc)
    mc = marginal_cost(tech)
    hvac = load_costs(2030).query("technology == 'HVAC overhead'").set_index("parameter").value
    line_cost = hvac["investment"] * (crf(wacc, hvac["lifetime"]) + hvac["FOM"] / 100) * LINES.km   # EUR per MW and year
    cf, demand = weather(K)
    n = pypsa.Network()
    n.set_snapshots(range(len(demand)))
    n.snapshot_weightings.loc[:, :] = K
    n.add("Carrier", ["solar-utility", "onwind", "CCGT", "OCGT", "shedding", "AC"])
    n.add("Bus", BUSES, v_nom=400.0, carrier="AC", x=[XY[b][0] for b in BUSES], y=[XY[b][1] for b in BUSES])
    for bus in BUSES:
        if DEMAND_SHARE[bus] > 0:
            n.add("Load", f"demand {bus}", bus=bus, p_set=(demand * DEMAND_SHARE[bus]).to_numpy())
        n.add("Generator", f"shedding {bus}", bus=bus, carrier="shedding", p_nom=demand.max(), marginal_cost=voll)
        units = [("solar-utility", SOLAR_YIELD[bus])] if bus in SOLAR_YIELD else []
        units += [("CCGT", 1.0), ("OCGT", 1.0)] if bus != "Velebit" else [("onwind", 1.0)]
        for k, y in units:
            n.add("Generator", f"{k} {bus}", bus=bus, carrier=k, p_nom_extendable=True, capital_cost=tech.fixed[k],
                  marginal_cost=mc[k], p_max_pu=(cf[k] * y).to_numpy() if k in ("solar-utility", "onwind") else 1.0)
    for name, r in LINES.iterrows():
        n.add("Line", name, bus0=r.bus0, bus1=r.bus1, x=r.x_ohm, r=0.0, length=r.km, s_nom=existing_MW, s_nom_min=existing_MW,
              s_nom_extendable=True, capital_cost=line_cost[name], carrier="AC")
    return n
