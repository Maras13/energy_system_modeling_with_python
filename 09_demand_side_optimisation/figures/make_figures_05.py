"""Original figures for lesson 5 (on-site optimisation: solar, battery, heat pump and hot-water tank).

Every number in a figure is computed here with the lesson's own models (the Linopy LP and the PyPSA network)
and checked against the value the lesson prints. Run from anywhere:
python 09_demand_side_optimisation/figures/make_figures_05.py   (solves four one-year models; about a minute)
"""
import logging
import sys
from pathlib import Path

import linopy
import numpy as np
import pandas as pd
import pypsa
import xarray as xr

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "tools")]
from site_data import EXPORT_PRICE, TWO_RATE, heat_pump_cop, house_loads, two_rate_tariff  # noqa: E402
from svgfig import INK, MUTED, PALETTE, Canvas, Chart  # noqa: E402

logging.getLogger("pypsa").setLevel(logging.WARNING)
logging.getLogger("linopy").setLevel(logging.WARNING)
BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE

# ---- the lesson's models --------------------------------------------------------------------------------
loads = house_loads(2024)
tariff = two_rate_tariff(loads.index)
cop_space = pd.Series(heat_pump_cop(loads["outdoor temperature (deg C)"], 35), index=loads.index)
cop_water = pd.Series(heat_pump_cop(loads["outdoor temperature (deg C)"], 60), index=loads.index)
SITE = {"battery power (kW)": 5.0, "efficiency": 0.95, "water heater (kW)": 1.5, "tank (kWh)": 7.0,
        "tank loss per hour": 0.01}


def site_model(period, pv_kwp=6.0, battery_kwh=10.0, wear=0.0, solar="solar per kWp"):
    d = loads.loc[period]
    hour = pd.RangeIndex(len(d), name="hour")
    arr = lambda x: xr.DataArray(np.asarray(x, dtype=float), coords=[hour])  # noqa: E731
    p_bat = SITE["battery power (kW)"] if battery_kwh > 0 else 0.0
    eta = SITE["efficiency"]
    m = linopy.Model()
    imp = m.add_variables(lower=0, coords=[hour], name="import")
    exp = m.add_variables(lower=0, coords=[hour], name="export")
    pv = m.add_variables(lower=0, upper=arr(pv_kwp * d[solar]), coords=[hour], name="pv")
    ch = m.add_variables(lower=0, upper=p_bat, coords=[hour], name="charge")
    dis = m.add_variables(lower=0, upper=p_bat, coords=[hour], name="discharge")
    soc = m.add_variables(lower=0, upper=battery_kwh, coords=[hour], name="soc")
    q_water = m.add_variables(lower=0, upper=SITE["water heater (kW)"], coords=[hour], name="water heat")
    tank = m.add_variables(lower=0, upper=SITE["tank (kWh)"], coords=[hour], name="tank")
    fixed_load = arr(d["appliances (kW)"] + d["space heat (kW)"] / cop_space[period])
    m.add_constraints(pv + imp + dis - exp - ch - q_water / arr(cop_water[period]) == fixed_load,
                      name="electricity balance")
    previous = lambda v: v.roll(hour=1)  # noqa: E731
    m.add_constraints(soc - previous(soc) - eta * ch + dis / eta == 0, name="battery balance")
    m.add_constraints(tank - (1 - SITE["tank loss per hour"]) * previous(tank) - q_water == -arr(d["hot water (kW)"]),
                      name="tank balance")
    m.add_objective((arr(tariff[period]) * imp).sum() - EXPORT_PRICE * exp.sum() + wear * dis.sum())
    status, condition = m.solve(solver_name="highs", output_flag=False)
    assert status == "ok", condition
    return m


def site_network(period, pv_kwp=6.0, battery_kwh=10.0, wear=0.0):
    d = loads.loc[period]
    n = pypsa.Network()
    n.set_snapshots(d.index)
    n.add("Carrier", ["electricity", "heat", "grid", "solar", "battery", "heat pump"])
    n.add("Bus", "electricity", carrier="electricity")
    n.add("Bus", "hot water", carrier="heat")
    n.add("Generator", "grid import", bus="electricity", carrier="grid", p_nom=100, marginal_cost=tariff[period])
    n.add("Generator", "grid export", bus="electricity", carrier="grid", p_nom=100, p_min_pu=-1, p_max_pu=0,
          marginal_cost=EXPORT_PRICE)
    n.add("Generator", "PV", bus="electricity", carrier="solar", p_nom=pv_kwp, p_max_pu=d["solar per kWp"])
    n.add("Load", "appliances and space heating", bus="electricity",
          p_set=d["appliances (kW)"] + d["space heat (kW)"] / cop_space[period])
    n.add("Load", "hot water use", bus="hot water", p_set=d["hot water (kW)"])
    if battery_kwh > 0:
        n.add("StorageUnit", "battery", bus="electricity", carrier="battery", p_nom=SITE["battery power (kW)"],
              max_hours=battery_kwh / SITE["battery power (kW)"], efficiency_store=SITE["efficiency"],
              efficiency_dispatch=SITE["efficiency"], cyclic_state_of_charge=True, marginal_cost=wear)
    n.add("Link", "water heater", bus0="electricity", bus1="hot water", carrier="heat pump", p_nom=1.0,
          efficiency=cop_water[period], p_max_pu=SITE["water heater (kW)"] / cop_water[period])
    n.add("Store", "tank", bus="hot water", carrier="heat", e_nom=SITE["tank (kWh)"],
          standing_loss=SITE["tank loss per hour"], e_cyclic=True)
    n.optimize(solver_name="highs", include_objective_constant=False, solver_options={"output_flag": False})
    return n


def results_of(n):
    imp, exp, pv = n.generators_t.p["grid import"], -n.generators_t.p["grid export"], n.generators_t.p["PV"]
    used = imp.sum() + pv.sum() - exp.sum()
    return {"bill": (imp * tariff[n.snapshots]).sum() - EXPORT_PRICE * exp.sum(),
            "self-consumption": (pv.sum() - exp.sum()) / pv.sum() if pv.sum() > 0 else np.nan,
            "self-sufficiency": 1 - imp.sum() / used}


winter, summer, year = slice("2024-01-22", "2024-01-28"), slice("2024-07-15", "2024-07-21"), slice("2024-01-01", "2024-12-31")
lp_w, lp_s = site_model(winter), site_model(summer)
assert round(lp_w.objective.value, 4) == 15.0610 and round(lp_s.objective.value, 4) == -10.6061
c_wear = 400 / (6000 * 0.9)
runs = {"grid only": site_network(year, pv_kwp=0.0, battery_kwh=0.0),
        "+ 6 kWp PV": site_network(year, battery_kwh=0.0),
        "+ PV + battery": site_network(year),
        "+ PV + battery, wear priced": site_network(year, wear=c_wear)}
res = pd.DataFrame({k: results_of(n) for k, n in runs.items()}).T
assert [round(v, 2) for v in res["bill"]] == [688.72, 144.25, -12.20, 52.14]
assert [round(v, 2) for v in res["self-consumption"].iloc[1:]] == [0.27, 0.47, 0.39]
assert [round(v, 2) for v in res["self-sufficiency"]] == [0.00, 0.36, 0.60, 0.51]
dis_free = runs["+ PV + battery"].storage_units_t.p_dispatch["battery"]
dis_wear = runs["+ PV + battery, wear priced"].storage_units_t.p_dispatch["battery"]
assert round(dis_free.sum() / 10, 2) == 218.34 and round(dis_wear.sum() / 10, 2) == 89.15


def night_bands(ch, price, lo, hi):
    night = (price == TWO_RATE["night (EUR/kWh)"]).to_numpy()
    k = 0
    while k < len(night):
        if night[k]:
            j = k
            while j < len(night) and night[j]:
                j += 1
            ch.items.insert(1, f'<rect x="{ch.X(k):.1f}" y="{ch.Y(hi):.1f}" width="{ch.X(j) - ch.X(k):.1f}" '
                               f'height="{ch.Y(lo) - ch.Y(hi):.1f}" fill="#eef1f7"/>')
            k = j
        else:
            k += 1


# ---- Figure 5.1: the site ---------------------------------------------------------------------------------
c = Canvas(780, 380, "Figure 5.1: the site, its energy flows and the PyPSA components that model them")


def comp(x, y, w, title, sub, kind, fill="#f4f8fc"):
    c.rect(x, y, w, 50, fill=fill)
    c.text(x + w / 2, y + 20, title, size=12, anchor="middle", weight="bold")
    c.text(x + w / 2, y + 36, sub, size=10, anchor="middle", color=MUTED)
    c.text(x + w / 2, y + 64, kind, size=10, anchor="middle", color=PURPLE)


comp(20, 40, 190, "grid", "buy 0.16 / 0.08 €/kWh, sell 0.05", "PyPSA: 2 Generators", fill="#eef1f7")
comp(20, 160, 190, "rooftop PV", "6 kWp", "PyPSA: Generator", fill="#fdf1de")
comp(20, 280, 190, "battery", "10 kWh, 5 kW, 95 % each way", "PyPSA: StorageUnit", fill="#e6f4f1")
c.line(300, 30, 300, 350, stroke=INK, sw=5)
c.text(300, 22, "electricity bus", size=11, anchor="middle", weight="bold")
c.text(300, 366, "PyPSA: Bus", size=10, anchor="middle", color=PURPLE)
c.line(212, 58, 296, 58, stroke=BLUE, sw=2, arrow=True)
c.line(296, 74, 212, 74, stroke=BLUE, sw=2, arrow=True)
c.text(254, 52, "import", size=10, anchor="middle", color=BLUE)
c.text(254, 88, "export", size=10, anchor="middle", color=BLUE)
c.line(212, 185, 296, 185, stroke=ORANGE, sw=2, arrow=True)
c.line(212, 298, 296, 298, stroke=GREEN, sw=2, arrow=True)
c.line(296, 314, 212, 314, stroke=GREEN, sw=2, arrow=True)
c.text(254, 292, "discharge", size=10, anchor="middle", color=GREEN)
c.text(254, 328, "charge", size=10, anchor="middle", color=GREEN)
comp(350, 40, 200, "appliances + space heating", "heat pump at 35 °C, COP from lesson 1", "PyPSA: Load")
c.line(304, 65, 348, 65, stroke=INK, sw=2, arrow=True)
comp(350, 190, 200, "water heater (heat pump)", "≤ 1.5 kW of heat, COP at 60 °C", "PyPSA: Link (efficiency = COP)",
     fill="#fde3e3")
c.line(304, 215, 348, 215, stroke=INK, sw=2, arrow=True)
c.line(600, 150, 600, 350, stroke=RED, sw=5)
c.text(600, 142, "hot-water bus", size=11, anchor="middle", weight="bold", color=RED)
c.text(600, 366, "PyPSA: Bus", size=10, anchor="middle", color=PURPLE)
c.line(552, 215, 596, 215, stroke=RED, sw=2, arrow=True)
comp(640, 170, 130, "tank", "7 kWh, 1 %/h loss", "PyPSA: Store", fill="#fde3e3")
c.line(604, 188, 638, 188, stroke=RED, sw=2, arrow=True)
c.line(638, 204, 604, 204, stroke=RED, sw=2, arrow=True)
comp(640, 280, 130, "hot water use", "2,911 kWh a year", "PyPSA: Load", fill="#fde3e3")
c.line(604, 305, 638, 305, stroke=RED, sw=2, arrow=True)
c.save(HERE / "05_site_schematic.svg")


# ---- Figures 5.2 and 5.3: one winter day and one summer day ------------------------------------------------
def day_figure(lp, period, date, title, fname, ylim, soc_note):
    sol = lp.solution.to_dataframe().set_index(loads.loc[period].index).loc[date]
    d = loads.loc[date]
    fixed = (d["appliances (kW)"] + d["space heat (kW)"] / cop_space[date]).to_numpy()
    water_el = (sol["water heat"] / cop_water[date]).to_numpy()
    sources = [("PV used", sol["pv"].to_numpy(), ORANGE), ("grid import", sol["import"].to_numpy(), BLUE),
               ("battery discharge", sol["discharge"].to_numpy(), GREEN)]
    uses = [("house: appliances + space heating", fixed, GREY), ("water heater", water_el, RED),
            ("battery charge", sol["charge"].to_numpy(), "#8fd0c4"), ("export", sol["export"].to_numpy(), PURPLE)]
    assert np.abs(sum(v for _, v, _ in sources) - sum(v for _, v, _ in uses)).max() < 1e-6
    price = tariff.loc[date]
    hrs = np.arange(24) + 0.5
    cc = Canvas(720, 600, title)
    top = Chart(720, 330, (0, 24), ylim, "", "kW (sources above zero, uses below)",
                xticks=range(0, 25, 3), xfmt="{:.0f}", margin=(62, 230, 26, 30))
    night_bands(top, price, *ylim)
    base = np.zeros(24)
    for lab, v, col in sources:                          # stacked upwards; zero-height bars are skipped
        on = v > 1e-9
        top.bars(hrs[on], list(v[on]), 0.8, color=col, bottom=list(base[on]), label=lab)
        base = base + v
    base = np.zeros(24)
    for lab, v, col in uses:                             # stacked downwards from zero
        on = v > 1e-9
        top.bars(hrs[on], list(v[on]), 0.8, color=col, bottom=list((base - v)[on]), label=lab)
        base = base - v
    top.plot([0, 24], [0, 0], color=INK, sw=1)
    top.text(top.X(0.3), top.mt + 12, "shaded: night rate", size=10, color=MUTED)
    top.legend(x=top.w - top.mr + 14, y=top.mt + 4)
    bottom = Chart(720, 270, (0, 24), (0, 11), "hour of the day", "stored energy (kWh)",
                   xticks=range(0, 25, 3), xfmt="{:.0f}", margin=(62, 230, 14, 52), yticks=range(0, 12, 2))
    night_bands(bottom, price, 0, 11)
    bottom.plot(np.arange(1, 25), sol["soc"].to_numpy(), color=GREEN, sw=2, label="battery charge (of 10 kWh)")
    bottom.plot(np.arange(1, 25), sol["tank"].to_numpy(), color=RED, sw=2, dash="5,3", label="heat in the tank (of 7 kWh)")
    bottom.text(bottom.X(0.3), bottom.Y(10.2), soc_note, size=10, color=MUTED)
    bottom.legend(x=bottom.w - bottom.mr + 14, y=bottom.mt + 4)
    cc.items += top.items
    cc.items.append('<g transform="translate(0,330)">')
    cc.items += bottom.items
    cc.items.append("</g>")
    cc.save(HERE / fname)
    return sol


sol_w = day_figure(lp_w, winter, "2024-01-24", "Figure 5.2: the site on a winter day (24 January 2024), as the LP runs it",
                   "05_winter_day.svg", (-8, 8), "values at the end of each hour")
assert round(sol_w["soc"].max(), 2) == 10.0
sol_s = day_figure(lp_s, summer, "2024-07-17", "Figure 5.3: the site on a summer day (17 July 2024), as the LP runs it",
                   "05_summer_day.svg", (-8, 8), "values at the end of each hour")

# ---- Figure 5.4: four scenarios over the year ---------------------------------------------------------------
c = Canvas(780, 340, "Figure 5.4: one year in four scenarios: the bill and the two solar measures")
names = ["grid only", "+ 6 kWp PV", "+ PV + battery", "+ PV + battery, wear priced"]
short = [("grid", "only"), ("+ 6 kWp", "PV"), ("+ PV +", "battery"), ("battery,", "wear priced")]
left = Chart(390, 300, (0.4, 4.6), (-100, 800), "", "electricity bill (€ a year)", xticks=[1, 2, 3, 4],
             xfmt=" ", yticks=range(-100, 801, 100), margin=(62, 12, 20, 42))
for k, nm in enumerate(names, start=1):
    v = res.loc[nm, "bill"]
    left.bars([k], [abs(v)], 0.6, color=[GREY, ORANGE, GREEN, BLUE][k - 1], bottom=[min(v, 0.0)])
    left.text(left.X(k), left.Y(max(v, 0)) - 5, f"{v:,.0f} €", size=10, anchor="middle")
    left.text(left.X(k), left.h - left.mb + 15, short[k - 1][0], size=10, anchor="middle")
    left.text(left.X(k), left.h - left.mb + 28, short[k - 1][1], size=10, anchor="middle")
left.plot([0.4, 4.6], [0, 0], color=INK, sw=1)
right = Chart(390, 300, (1.4, 4.6), (0, 100), "", "share of the year (%)", xticks=[2, 3, 4], xfmt=" ",
              yticks=range(0, 101, 20), margin=(56, 18, 20, 42))
for k, nm in enumerate(names[1:], start=2):
    sc, ss = res.loc[nm, "self-consumption"] * 100, res.loc[nm, "self-sufficiency"] * 100
    right.bars([k - 0.17], [sc], 0.32, color=ORANGE, label="self-consumption (PV used on site / PV produced)" if k == 2 else None)
    right.bars([k + 0.17], [ss], 0.32, color=BLUE, label="self-sufficiency (1 − import / electricity used)" if k == 2 else None)
    right.text(right.X(k - 0.17), right.Y(sc) - 4, f"{sc:.0f}", size=10, anchor="middle")
    right.text(right.X(k + 0.17), right.Y(ss) - 4, f"{ss:.0f}", size=10, anchor="middle")
    right.text(right.X(k), right.h - right.mb + 15, short[k - 1][0], size=10, anchor="middle")
    right.text(right.X(k), right.h - right.mb + 28, short[k - 1][1], size=10, anchor="middle")
right.legend(x=right.ml + 8, y=right.mt + 2)
c.items.append('<g transform="translate(0,30)">')
c.items += left.items
c.items.append("</g>")
c.items.append('<g transform="translate(390,30)">')
c.items += right.items
c.items.append("</g>")
c.text(20, 22, "Bill (export income counted as negative)", size=12, weight="bold")
c.text(410, 22, "Solar power used on site, and home-made electricity", size=12, weight="bold")
c.save(HERE / "05_scenarios.svg")

# ---- Figure 5.5: battery use by month, with and without the wear cost ----------------------------------------
mf = dis_free.resample("MS").sum()
mw = dis_wear.resample("MS").sum()
months = np.arange(1, 13)
ch = Chart(680, 330, (0.4, 12.6), (0, 300), "", "electricity discharged from the battery (kWh per month)",
           "Figure 5.5: battery use by month, with and without a wear cost", xticks=list(months), xfmt="{:.0f}",
           yticks=range(0, 301, 50))
ch.bars(months - 0.2, list(mf), 0.38, color=GREEN,
        label=f"wear not priced: {dis_free.sum():,.0f} kWh = {dis_free.sum() / 10:.0f} full cycles a year")
ch.bars(months + 0.2, list(mw), 0.38, color=BLUE,
        label=f"wear priced at {c_wear:.3f} €/kWh: {dis_wear.sum():,.0f} kWh = {dis_wear.sum() / 10:.0f} cycles")
labels = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
ch.items = [next((s[: -len(f"{k}</text>")] + f"{labels[k - 1]}</text>" for k in months
                  if f'y="{ch.h - ch.mb + 16}"' in s and s.endswith(f">{k}</text>")), s) for s in ch.items]
ch.legend(x=ch.ml + 12, y=ch.mt + 4)
ch.save(HERE / "05_battery_by_month.svg")

print("lesson 5: 5 figures written and checked")
