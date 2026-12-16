"""Original figures for lesson 6 (data centres: PUE, cooling, water and waste heat).

Every number in a figure is computed here with the lesson's own models (the hourly cooling model and the
heat-reuse LP) and checked against the value the lesson prints. Run from anywhere:
python 09_demand_side_optimisation/figures/make_figures_06.py   (two one-year LPs; a few seconds)
"""
import logging
import sys
from pathlib import Path

import linopy
import numpy as np
import pandas as pd
import xarray as xr

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "tools")]
from site_data import DATA_CENTRE, KELVIN, datacentre_data  # noqa: E402
from svgfig import INK, MUTED, PALETTE, Canvas, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE
logging.getLogger("linopy").setLevel(logging.WARNING)

# ---- the lesson's models (copied from 06_data_centres.ipynb) ----------------------------------------------
dc = datacentre_data(2024)
it, t_out, price = dc["IT load (MW)"], dc["outdoor temperature (deg C)"], dc["electricity price (EUR/MWh)"]
UPS_EFF, LIGHTS = DATA_CENTRE["UPS efficiency"], DATA_CENTRE["lighting and offices (MW)"]
AIR_FANS, PUMPS, OUTDOOR_FANS, APPROACH, LOOP_DT = 0.05, 0.015, 0.02, 4.0, 6.0


def cooling_model(t_supply=12.0, free_cooling=True):
    ups = it * (1 / UPS_EFF - 1)
    air_fans = AIR_FANS * (it + ups + LIGHTS)
    heat = it + ups + LIGHTS + air_fans
    t_return = t_supply + LOOP_DT
    free = ((t_return - APPROACH - t_out) / (t_return - t_supply)).clip(0, 1) if free_cooling else 0 * t_out
    t_evap = t_supply - 4 + KELVIN
    t_cond = np.maximum(t_out, 10) + 10 + KELVIN
    cop = 0.5 * t_evap / (t_cond - t_evap)
    out = pd.DataFrame({"IT": it, "UPS losses": ups, "lighting": LIGHTS + 0 * it, "air handlers": air_fans,
                        "pumps": PUMPS * heat, "outdoor fans": OUTDOOR_FANS * heat,
                        "chiller": (1 - free) * heat / cop})
    out["total"] = out.sum(axis=1)
    out["heat to remove"], out["free-cooling share"], out["chiller COP"] = heat, free, cop
    out["cooling MW per MW of heat"] = (1 - free) / cop + PUMPS + OUTDOOR_FANS
    return out


parts = ["IT", "UPS losses", "lighting", "air handlers", "pumps", "outdoor fans", "chiller"]
names = ["chiller only, 12 deg C", "free cooling, 12 deg C", "free cooling, 20 deg C"]
designs = {names[0]: cooling_model(12.0, free_cooling=False), names[1]: cooling_model(12.0),
           names[2]: cooling_model(20.0)}
summary = pd.DataFrame({k: m[parts].sum() for k, m in designs.items()}).T
summary["total (MWh)"] = summary[parts].sum(axis=1)
summary["PUE"] = summary["total (MWh)"] / summary["IT"]
assert [round(v, 2) for v in summary["PUE"]] == [1.31, 1.27, 1.21]
assert [round(v, 2) for v in summary["chiller"]] == [902.60, 627.88, 229.86]
assert [int((m["free-cooling share"] >= 1).sum()) for m in designs.values()] == [0, 2675, 5411]
best = designs[names[2]]

LITRES_PER_KWH_HEAT = 3600 / 2440 * 1.25
water_all = LITRES_PER_KWH_HEAT * best["total"].sum()                               # m3 a year
water_hybrid = LITRES_PER_KWH_HEAT * (best["total"] * (1 - best["free-cooling share"])).sum()
assert round(water_all) == 14680 and round(water_hybrid) == 4201

T_DH = 70.0
t_source = 20.0 + LOOP_DT - 5
COP_HP = 0.5 * (T_DH + KELVIN) / (T_DH - t_source)
HEAT_PRICE = 45.0


def heat_reuse(store_mwh=5.0, hp_mw=1.0, cooling=best, cop=COP_HP):
    hour = pd.RangeIndex(len(dc), name="hour")
    arr = lambda x: xr.DataArray(np.asarray(x, dtype=float), coords=[hour])  # noqa: E731
    m = linopy.Model()
    q = m.add_variables(lower=0, upper=hp_mw, coords=[hour], name="heat pump heat")
    d = m.add_variables(lower=0, upper=arr(dc["district heat demand (MW)"]), coords=[hour], name="heat sold")
    s = m.add_variables(lower=0, upper=store_mwh, coords=[hour], name="store")
    m.add_constraints(q * (cop - 1) / cop <= arr(cooling["heat to remove"]), name="waste heat available")
    m.add_constraints(s - 0.995 * s.roll(hour=1) - q + d == 0, name="store balance")
    value = (HEAT_PRICE * d - arr(price) * q / cop
             + arr(price * cooling["cooling MW per MW of heat"]) * q * (cop - 1) / cop)
    m.add_objective(-value.sum())
    status, condition = m.solve(solver_name="highs", output_flag=False)
    assert status == "ok", condition
    return m


m0, m5 = heat_reuse(store_mwh=0.0), heat_reuse(store_mwh=5.0)
assert round(-m0.objective.value / 1000, 3) == 68.880 and round(-m5.objective.value / 1000, 3) == 76.538
sol = pd.DataFrame({k: m5.solution[k].to_numpy() for k in ["heat pump heat", "heat sold", "store"]}, index=dc.index)
q_tot, sold_tot = sol["heat pump heat"].sum(), sol["heat sold"].sum()
elec_tot = q_tot / COP_HP
reused_tot = q_tot - elec_tot
cool_saved = (sol["heat pump heat"] * (COP_HP - 1) / COP_HP * best["cooling MW per MW of heat"]).sum()
assert round(sold_tot, 1) == 5534.6 and round(elec_tot, 1) == 1596.7 and round(cool_saved, 1) == 207.3
assert round(reused_tot / best["total"].sum(), 3) == 0.502 and int((sol["heat pump heat"] > 1e-6).sum()) == 5903

# ---- Figure 6.1: where the electricity goes, three designs -------------------------------------------------
cols = {"IT": GREY, "UPS losses": PURPLE, "lighting": "#b9b9b9", "air handlers": ORANGE, "pumps": "#8fd0c4",
        "outdoor fans": GREEN, "chiller": BLUE}
short = [("chiller only", "12 °C water"), ("free cooling", "12 °C water"), ("free cooling", "20 °C water")]
ch = Chart(720, 380, (0.4, 3.6), (0, 9000), "", "electricity a year (MWh)",
           "Figure 6.1: where a 1 MW data centre's electricity goes, in three cooling designs",
           xticks=[1, 2, 3], xfmt=" ", yticks=range(0, 9001, 1000), margin=(66, 200, 26, 46))
for p in parts:                                   # stacked from the bottom, IT first
    base = summary[parts[: parts.index(p)]].sum(axis=1).to_numpy()
    ch.bars([1, 2, 3], list(summary[p]), 0.55, color=cols[p], bottom=list(base), label=p)
for k, nm in enumerate(names, start=1):
    tot = summary.loc[nm, "total (MWh)"]
    cool = summary.loc[nm, ["air handlers", "pumps", "outdoor fans", "chiller"]].sum()
    ch.text(ch.X(k), ch.Y(tot) - 18, f"PUE {summary.loc[nm, 'PUE']:.2f}", size=11, anchor="middle", weight="bold")
    ch.text(ch.X(k), ch.Y(tot) - 5, f"cooling {cool / tot:.0%} of total", size=10, anchor="middle", color=MUTED)
    ch.text(ch.X(k), ch.h - ch.mb + 15, short[k - 1][0], size=10, anchor="middle")
    ch.text(ch.X(k), ch.h - ch.mb + 28, short[k - 1][1], size=10, anchor="middle")
ch._legend.reverse()                              # legend top-down in the same order as the stack
ch.legend(x=ch.w - ch.mr + 14, y=ch.mt + 10)
ch.save(HERE / "06_power_breakdown.svg")
cool_share = [summary.loc[nm, ["air handlers", "pumps", "outdoor fans", "chiller"]].sum() / summary.loc[nm, "total (MWh)"]
              for nm in names]
assert [round(v, 3) for v in cool_share] == [0.176, 0.149, 0.106]

# ---- Figure 6.2: free cooling against the outdoor temperature ---------------------------------------------
c = Canvas(720, 520, "Figure 6.2: the free-cooling share against the outdoor temperature, and how often each temperature occurs")
T = np.linspace(-5, 32, 371)
top = Chart(720, 270, (-5, 32), (0, 1.05), "", "free-cooling share f", xticks=range(-5, 33, 5),
            yticks=[0, 0.25, 0.5, 0.75, 1.0], yfmt="{:.2f}", margin=(66, 24, 20, 30))
for ts, col, sw in [(20.0, RED, 4.0), (12.0, BLUE, 2.0)]:          # red drawn wider underneath, so both show
    tr = ts + LOOP_DT
    kinks = np.array([-5, ts - APPROACH, tr - APPROACH, 32])          # f is straight between these points
    f = np.clip((tr - APPROACH - kinks) / (tr - ts), 0, 1)
    assert np.allclose(np.interp(T, kinks, f), np.clip((tr - APPROACH - T) / (tr - ts), 0, 1))
    top.plot(kinks, f, color=col, sw=sw, label=f"chilled water at {ts:.0f} °C (returns at {tr:.0f} °C)")
    top.plot([ts - APPROACH] * 2, [0, 1.0], color=col, sw=1, dash="3,3")
    top.plot([tr - APPROACH] * 2, [0, 1.0], color=col, sw=1, dash="3,3")
top.label(8, 1.0, "all free below 8 °C", dx=-4, dy=-6, size=10, color=BLUE, anchor="end")
top.label(14, 0.0, "chiller only above 14 °C", dx=4, dy=-6, size=10, color=BLUE)
top.label(16, 1.0, "all free below 16 °C", dx=4, dy=-6, size=10, color=RED)
top.label(22, 0.0, "chiller only above 22 °C", dx=4, dy=-20, size=10, color=RED)
top._legend.reverse()
top.legend(x=top.ml + 8, y=top.Y(0.42))
hist = np.histogram(t_out, bins=np.arange(-5, 33, 1))[0]
assert hist.sum() == len(t_out)                                      # no hour outside -5..32 deg C
bot = Chart(720, 250, (-5, 32), (0, 700), "outdoor temperature (°C)", "hours a year",
            xticks=range(-5, 33, 5), yticks=range(0, 701, 100), margin=(66, 24, 10, 46))
b_edges = np.arange(-5, 32, 1)
colors = [BLUE if e + 1 <= 8 else (RED if e + 1 <= 16 else GREY) for e in b_edges]
for e, h, col in zip(b_edges, hist, colors):
    if h > 0:
        bot.bars([e + 0.5], [h], 0.9, color=col)
n8, n16 = int((t_out <= 8).sum()), int((t_out <= 16).sum())
assert (n8, n16) == (2675, 5411)                                     # the lesson's full free-cooling hours
bot.text(bot.X(-4.5), bot.mt + 18, f"blue: ≤ 8 °C, {n8:,} hours", size=10, color=BLUE)
bot.text(bot.X(-4.5), bot.mt + 32, f"blue + red: ≤ 16 °C, {n16:,} hours", size=10, color=RED)
c.items += top.items
c.items.append('<g transform="translate(0,270)">')
c.items += bot.items
c.items.append("</g>")
c.save(HERE / "06_free_cooling.svg")

# ---- Figure 6.3: PUE and free cooling by month ---------------------------------------------------------------
pue_m = best["total"].resample("MS").sum() / best["IT"].resample("MS").sum()
free_m = best["free-cooling share"].resample("MS").mean()
tout_m = t_out.resample("MS").mean()
assert [round(v, 2) for v in pue_m] == [1.17, 1.17, 1.17, 1.18, 1.21, 1.26, 1.29, 1.27, 1.24, 1.18, 1.17, 1.17]
months = np.arange(1, 13)
mlab = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
c = Canvas(780, 360, "Figure 6.3: the PUE and the free-cooling share by month (free cooling, 20 deg C water)")
left = Chart(390, 330, (0.4, 12.6), (1.0, 1.35), "", "PUE (total / IT energy)", xticks=list(months),
             xfmt="{:.0f}", yticks=[1.0, 1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35], yfmt="{:.2f}", margin=(62, 12, 50, 40))
left.bars(months, [v - 1.0 for v in pue_m], 0.65, color=BLUE, bottom=[1.0] * 12)
for k, v in zip(months, pue_m):
    left.text(left.X(k), left.Y(v) - 4, f"{v:.2f}", size=9, anchor="middle")
right = Chart(390, 330, (0.4, 12.6), (0, 100), "", "free-cooling share (%) / mean outdoor (°C)",
              xticks=list(months), xfmt="{:.0f}", yticks=range(0, 101, 20), margin=(56, 14, 50, 40))
right.bars(months, list(free_m * 100), 0.65, color=GREEN, label="free-cooling share (%)")
right.plot(months, list(tout_m), color=RED, sw=2, label="mean outdoor temperature (°C)")
right.points(months, list(tout_m), color=RED, r=3)
right.legend(x=right.ml + 4, y=16)                   # above the plot area
for chx in (left, right):
    chx.items = [next((s[: -len(f"{k}</text>")] + f"{mlab[k - 1]}</text>" for k in months
                       if f'y="{chx.h - chx.mb + 16}"' in s and s.endswith(f">{k}</text>")), s) for s in chx.items]
c.items.append('<g transform="translate(0,30)">')
c.items += left.items
c.items.append("</g>")
c.items.append('<g transform="translate(390,30)">')
c.items += right.items
c.items.append("</g>")
c.text(20, 22, "PUE: lowest in winter, highest in July", size=12, weight="bold")
c.text(410, 22, "Free cooling does almost everything from October to April", size=12, weight="bold")
c.save(HERE / "06_monthly_pue.svg")

# ---- Figure 6.4: water a year, three ways to reject the heat ----------------------------------------------------
it_mwh = best["IT"].sum()
vals = [water_all, water_hybrid, 0.0]
labs = [("evaporate", "all the heat"), ("evaporate only when", "free cooling is not enough"), ("dry coolers", "only")]
ch = Chart(640, 340, (0.4, 3.6), (0, 16000), "", "water used (m³ a year)",
           "Figure 6.4: water used in a year by three ways of rejecting the heat (free cooling, 20 deg C water)",
           xticks=[1, 2, 3], xfmt=" ", yticks=range(0, 16001, 2000), yfmt="{:,.0f}", margin=(70, 20, 24, 46))
for k, (v, col) in enumerate(zip(vals, [BLUE, GREEN, GREY]), start=1):
    if v > 0:
        ch.bars([k], [v], 0.55, color=col)
    ch.text(ch.X(k), ch.Y(v) - 20, f"{v:,.0f} m³", size=11, anchor="middle", weight="bold")
    ch.text(ch.X(k), ch.Y(v) - 6, f"WUE {v / it_mwh:.2f} L per kWh IT", size=10, anchor="middle", color=MUTED)
    ch.text(ch.X(k), ch.h - ch.mb + 15, labs[k - 1][0], size=10, anchor="middle")
    ch.text(ch.X(k), ch.h - ch.mb + 28, labs[k - 1][1], size=10, anchor="middle")
assert [round(v / it_mwh, 2) for v in vals] == [2.23, 0.64, 0.0]
ch.save(HERE / "06_water.svg")

# ---- Figure 6.5: the heat pump and the store in a winter week and a summer week --------------------------------
def flat_runs(xs, ys, nd=3):
    # Keep only the ends of runs of equal values (to nd decimals): the same line, far fewer points in the file.
    ys = np.round(np.asarray(ys, dtype=float), nd) + 0.0
    keep = [k for k in range(len(ys)) if k in (0, len(ys) - 1) or not (ys[k - 1] == ys[k] == ys[k + 1])]
    return np.asarray(xs)[keep], ys[keep]


weeks = [("2024-01-22", "2024-01-28", "a winter week (22–28 January)"),
         ("2024-07-15", "2024-07-21", "a summer week (15–21 July)")]
c = Canvas(780, 640, "Figure 6.5: the heat pump and the 5 MWh store, hour by hour, in a winter and a summer week")
for col_i, (a, b, title) in enumerate(weeks):
    w = sol.loc[a:b]
    dem, pr = dc.loc[a:b, "district heat demand (MW)"], price.loc[a:b]
    hrs = np.arange(len(w)) + 0.5
    x0 = col_i * 390
    p1 = Chart(390, 270, (0, 168), (0, 3.0), "", "heat (MW)", xticks=range(0, 169, 24), xfmt=" ",
               yticks=[0, 0.5, 1, 1.5, 2, 2.5, 3], margin=(56, 14, 60, 16))
    p1.plot(*flat_runs(hrs, w["heat sold"]), color="#9cc3e6", sw=5, label="heat sold by the data centre")  # wide band
    p1.plot(*flat_runs(hrs, dem), color=GREY, sw=1.4, label="town's heat demand (the boiler covers the rest)")
    p1.plot(*flat_runs(hrs, w["heat pump heat"]), color=RED, sw=1.6, dash="4,2", label="heat-pump output")
    p1.legend(x=p1.ml + 4, y=12)                         # above the plot area
    p2 = Chart(390, 150, (0, 168), (0, 5.5), "", "store (MWh)", xticks=range(0, 169, 24), xfmt=" ",
               yticks=[0, 1, 2, 3, 4, 5], margin=(56, 14, 8, 16))
    p2.plot(*flat_runs(hrs, w["store"]), color=GREEN, sw=1.8)
    p3 = Chart(390, 190, (0, 168), (0, 180), "hours from Monday 00:00", "price (€/MWh)",
               xticks=range(0, 169, 24), xfmt="{:.0f}", yticks=range(0, 181, 60), margin=(56, 14, 8, 46))
    p3.plot(hrs, pr.to_numpy(), color=PURPLE, sw=1.4)
    c.text(x0 + 56, 22, title, size=12, weight="bold")
    for chx, dy in [(p1, 30), (p2, 300), (p3, 450)]:
        c.items.append(f'<g transform="translate({x0},{dy})">')
        c.items += chx.items
        c.items.append("</g>")
    assert (w["heat sold"] <= dem + 1e-6).all() and (w["heat pump heat"] <= 1 + 1e-6).all()
c.save(HERE / "06_heat_reuse_weeks.svg")
win, summ = sol.loc["2024-01-22":"2024-01-28"], sol.loc["2024-07-15":"2024-07-21"]
week_stats = {"winter running hours": int((win["heat pump heat"] > 1e-6).sum()),
              "summer running hours": int((summ["heat pump heat"] > 1e-6).sum()),
              "summer store max": round(summ["store"].max(), 2), "winter store max": round(win["store"].max(), 2)}
on = summ["heat pump heat"] > 1e-6
p_summer = price.loc["2024-07-15":"2024-07-21"]
assert (week_stats["winter running hours"], week_stats["summer running hours"]) == (168, 48)
assert int((summ["heat pump heat"] > 0.999).sum()) == 39 and week_stats["winter store max"] == 0.0
assert (round(p_summer[on].mean(), 1), round(p_summer[~on].mean(), 1)) == (91.1, 123.8)

# ---- Figure 6.6: one year of heat reuse as an energy balance --------------------------------------------------
c = Canvas(780, 380, "Figure 6.6: one year of heat reuse with the 5 MWh store, as an energy balance (MWh)")
c.rect(20, 40, 200, 90, fill="#eef1f7")
c.text(120, 64, "data centre", size=13, anchor="middle", weight="bold")
c.text(120, 82, f"uses {best['total'].sum():,.0f} MWh of electricity", size=10, anchor="middle", color=MUTED)
c.text(120, 98, f"= {best['total'].sum():,.0f} MWh of heat", size=10, anchor="middle", color=MUTED)
c.text(120, 116, f"PUE {summary.loc[names[2], 'PUE']:.2f} (unchanged)", size=10, anchor="middle", color=MUTED)
c.rect(320, 40, 170, 90, fill="#fde3e3")
c.text(405, 64, "heat pump", size=13, anchor="middle", weight="bold")
c.text(405, 82, f"COP {COP_HP:.1f}: 26 °C → 70 °C", size=10, anchor="middle", color=MUTED)
c.text(405, 98, f"runs {int((sol['heat pump heat'] > 1e-6).sum()):,} of 8,784 hours", size=10, anchor="middle", color=MUTED)
c.rect(590, 40, 170, 90, fill="#e6f4f1")
c.text(675, 64, "district heating", size=13, anchor="middle", weight="bold")
c.text(675, 82, "town next door", size=10, anchor="middle", color=MUTED)
share = sold_tot / dc["district heat demand (MW)"].sum()
c.text(675, 98, f"{share:.0%} of its heat", size=10, anchor="middle", color=MUTED)
c.line(222, 85, 316, 85, stroke=RED, sw=4, arrow=True)
c.text(269, 74, f"{reused_tot:,.0f}", size=12, anchor="middle", weight="bold", color=RED)
c.text(269, 116, "waste heat", size=10, anchor="middle", color=RED)
c.line(405, 176, 405, 134, stroke=BLUE, sw=3, arrow=True)
c.rect(330, 176, 150, 44, fill="#f4f8fc")
c.text(405, 194, "grid electricity", size=11, anchor="middle", weight="bold")
c.text(405, 210, f"{elec_tot:,.0f}", size=12, anchor="middle", weight="bold", color=BLUE)
c.line(492, 85, 586, 85, stroke=ORANGE, sw=5, arrow=True)
c.text(539, 74, f"{sold_tot:,.0f}", size=12, anchor="middle", weight="bold", color=ORANGE)
c.text(539, 116, "heat sold", size=10, anchor="middle", color=ORANGE)
c.text(539, 130, f"+ {q_tot - sold_tot:,.0f} lost in the store", size=9, anchor="middle", color=MUTED)
c.text(20, 262, f"Balance: {reused_tot:,.0f} + {elec_tot:,.0f} = {q_tot:,.0f} MWh of heat from the heat pump",
       size=11)
c.text(20, 280, f"= {sold_tot:,.0f} sold + {q_tot - sold_tot:,.0f} store losses.", size=11)
c.text(20, 308, f"ERF = waste heat reused / data-centre energy = {reused_tot:,.0f} / {best['total'].sum():,.0f}"
       f" = {reused_tot / best['total'].sum():.2f}", size=11, weight="bold")
c.text(20, 336, f"Bonus: the data centre's own cooling uses {cool_saved:,.0f} MWh less, because the heat pump",
       size=11, color=MUTED)
c.text(20, 352, "takes heat that the chiller and dry coolers would otherwise have to remove.", size=11, color=MUTED)
assert abs(reused_tot + elec_tot - q_tot) < 1e-9 and q_tot >= sold_tot
c.save(HERE / "06_heat_reuse_balance.svg")

print("lesson 6: 6 figures written and checked")
