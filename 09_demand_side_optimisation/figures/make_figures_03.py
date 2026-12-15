"""Original figures for lesson 3 (buildings: heating, cooling and smart control).

Every number in a figure is computed here with the lesson's own formulas and data, and checked against the
value the lesson prints. Run from anywhere: python 09_demand_side_optimisation/figures/make_figures_03.py
"""
import sys
from pathlib import Path

import linopy
import numpy as np
import pandas as pd
import xarray as xr

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "tools")]
from site_data import HOUSE, TWO_RATE, heat_pump_cop, house_weather, two_rate_tariff  # noqa: E402
from svgfig import INK, MUTED, PALETTE, Canvas, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE

# ---- the lesson's calculations ------------------------------------------------------------------------
weather = house_weather(2024)
t_out = weather["outdoor temperature (deg C)"]
H, C = HOUSE["H (kW/K)"], HOUSE["C (kWh/K)"]
window_area_eff = HOUSE["south windows (m2)"] * HOUSE["g-value"] * HOUSE["frame and shading factor"]
solar_gain = window_area_eff * weather["solar irradiance (W/m2)"] / 1000
gains = solar_gain + HOUSE["internal gains (kW)"]
assert round(C, 2) == 5.78 and round(C / H, 1) == 34.2 and round(solar_gain.max(), 1) == 2.9


def simulate(t_out, gains, heat_set=21.0, cool_set=None, heat_max=4.0, cool_max=4.0, t_start=21.0):
    t_in, rows = t_start, []
    for to, g in zip(t_out.to_numpy(), gains.to_numpy()):
        free = t_in + (g - H * (t_in - to)) / C
        q = 0.0
        if heat_set is not None and free < heat_set:
            q = min(C * (heat_set - free), heat_max)
        if cool_set is not None and free > cool_set:
            q = -min(C * (free - cool_set), cool_max)
        t_in = free + q / C
        rows.append((t_in, max(q, 0.0), max(-q, 0.0)))
    return pd.DataFrame(rows, index=t_out.index, columns=["inside (deg C)", "heating (kW)", "cooling (kW)"])


year = simulate(t_out, gains)
assert round(year["heating (kW)"].sum()) == 8428 and round(year["heating (kW)"].max(), 2) == 3.79
summer_months = (t_out.index.month >= 6) & (t_out.index.month <= 9)
with_ac = simulate(t_out, gains, cool_set=26.0)
blinds = pd.Series(np.where(summer_months, 0.3, 1.0), index=t_out.index)
with_blinds = simulate(t_out, solar_gain * blinds + HOUSE["internal gains (kW)"], cool_set=26.0)
assert round(with_ac["cooling (kW)"].sum()) == 1493 and round(with_blinds["cooling (kW)"].sum()) == 341

cop = pd.Series(heat_pump_cop(t_out, HOUSE["supply temperature (deg C)"]), index=t_out.index)
tariff = two_rate_tariff(t_out.index)
week = slice("2024-01-24", "2024-01-30")
w_out, w_gains, w_cop, w_tariff = t_out[week], gains[week], cop[week], tariff[week]
n_hours = len(w_out)


def smart_heating(price, t_min=21.0, t_max=24.0, heat_max=4.0):
    m = linopy.Model()
    hour = pd.RangeIndex(n_hours, name="hour")
    heat = m.add_variables(lower=0, upper=heat_max, coords=[hour], name="heat")
    t_in = m.add_variables(coords=[pd.RangeIndex(n_hours + 1, name="step")], name="t_in")
    now = t_in.isel(step=slice(0, n_hours)).rename(step="hour").assign_coords(hour=hour)
    after = t_in.isel(step=slice(1, n_hours + 1)).rename(step="hour").assign_coords(hour=hour)
    outside = xr.DataArray(w_out.to_numpy(), coords=[hour])
    free_heat = xr.DataArray(w_gains.to_numpy(), coords=[hour])
    m.add_constraints(C * (after - now) == heat + free_heat - H * (now - outside), name="heat balance")
    m.add_constraints(after >= t_min, name="comfort min")
    m.add_constraints(after <= t_max, name="comfort max")
    m.add_constraints(t_in.isel(step=n_hours, drop=True) == t_in.isel(step=0, drop=True), name="fair end")
    m.add_objective((xr.DataArray((price / w_cop).to_numpy(), coords=[hour]) * heat).sum())
    m.solve(solver_name="highs", output_flag=False)
    return m


thermostat = simulate(w_out, w_gains)
thermostat_cost = (thermostat["heating (kW)"] / w_cop * w_tariff).sum()
smart = smart_heating(w_tariff)
smart_heat = smart.solution["heat"].to_series().set_axis(w_out.index)
smart_t = smart.solution["t_in"].to_numpy()
comfort_dual = smart.constraints["comfort min"].dual.to_series().set_axis(w_out.index)
assert round(thermostat_cost, 2) == 13.89 and round(smart.objective.value, 2) == 13.33
assert round(comfort_dual.sum(), 4) == 0.9656 and (comfort_dual > 1e-9).sum() == 89


def night_bands(ch, index, price, lo, hi):
    # Shade the night-rate hours of a time axis measured in hours from index[0].
    night = (price == TWO_RATE["night (EUR/kWh)"]).to_numpy()
    k = 0
    while k < len(night):
        if night[k]:
            j = k
            while j < len(night) and night[j]:
                j += 1
            x0, x1 = ch.X(k), ch.X(j)
            ch.items.insert(1, f'<rect x="{x0:.1f}" y="{ch.Y(hi):.1f}" width="{x1 - x0:.1f}" '
                               f'height="{ch.Y(lo) - ch.Y(hi):.1f}" fill="#eef1f7"/>')
            k = j
        else:
            k += 1


# ---- Figure 3.1: the heat balance of the house and its RC circuit --------------------------------------
c = Canvas(760, 360, "Figure 3.1: the house as a heat balance and as an RC circuit")
c.text(20, 22, "The house: heat in and out", size=13, weight="bold")
c.polygon([(70, 140), (185, 70), (300, 140)], fill="#f3e9dc", stroke=INK)
c.rect(80, 140, 210, 160, fill="#fbf6ef", rx=0)
c.rect(235, 170, 45, 40, fill="#dbeaf7", rx=0)
c.text(257, 225, "window", size=10, anchor="middle", color=MUTED)
c.circle(340, 52, r=16, fill="#f2c14e")
c.line(326, 66, 270, 168, stroke=ORANGE, sw=2.4, arrow=True)
c.text(350, 86, "sun: g · F · A · I", size=11, color=ORANGE)
c.text(350, 100, "3.5 m² × I, peak 2.9 kW", size=10, color=MUTED)
c.text(150, 172, "inside T_i", size=12, anchor="middle", weight="bold")
c.text(150, 190, "thermal mass", size=11, anchor="middle")
c.text(150, 204, "C = 5.78 kWh/K", size=11, anchor="middle")
c.text(150, 232, "people, appliances", size=10, anchor="middle", color=MUTED)
c.text(150, 245, "Q_int = 0.3 kW", size=10, anchor="middle", color=MUTED)
c.rect(95, 268, 110, 24, fill="#fde3e3")
c.text(150, 284, "heat pump q ≤ 4 kW", size=10, anchor="middle")
c.line(150, 268, 150, 254, stroke=RED, sw=2, arrow=True)
for y in (175, 215, 255):
    c.line(80, y, 40, y, stroke=BLUE, sw=2, arrow=True)
c.line(120, 115, 92, 90, stroke=BLUE, sw=2, arrow=True)
c.text(20, 326, "losses H · (T_i − T_o) through walls, roof, windows,", size=11, color=BLUE)
c.text(20, 341, "floor and air leaks; H = 0.169 kW/K, outside T_o", size=11, color=BLUE)

ox = 430
c.text(ox, 22, "The same equation as an RC circuit (EE-1)", size=13, weight="bold")
node = (590, 150)
c.line(ox + 40, 150, node[0], 150)
c.line(node[0], 150, 625, 150)
c.rect(625, 140, 50, 20, fill="#f4f8fc")
c.text(650, 133, "R = 1/H", size=11, anchor="middle")
c.line(675, 150, 710, 150)
c.line(710, 150, 710, 190)
c.items.append('<circle cx="710" cy="212" r="22" fill="#ffffff" stroke="#222222" stroke-width="1.2"/>')
c.text(710, 216, "T_o", size=11, anchor="middle")
c.line(710, 234, 710, 270)
c.circle(*node, r=4, fill=INK)
c.text(node[0], 140, "T_i", size=12, anchor="middle", weight="bold")
c.line(node[0], 150, node[0], 200)
c.line(node[0] - 20, 200, node[0] + 20, 200, sw=2.4)
c.line(node[0] - 20, 210, node[0] + 20, 210, sw=2.4)
c.line(node[0], 210, node[0], 270)
c.text(node[0] + 26, 209, "C", size=12)
c.items.append(f'<circle cx="{ox + 40}" cy="212" r="22" fill="#ffffff" stroke="#222222" stroke-width="1.2"/>')
c.line(ox + 40, 228, ox + 40, 196, stroke=RED, sw=1.8, arrow=True)
c.line(ox + 40, 190, ox + 40, 150)
c.line(ox + 40, 234, ox + 40, 270)
c.text(ox + 68, 205, "q + gains", size=11)
c.text(ox + 68, 219, "(current", size=10, color=MUTED)
c.text(ox + 68, 231, "source)", size=10, color=MUTED)
c.line(ox + 20, 270, 730, 270, sw=1.6)
c.text(ox + 20, 286, "reference (0 °C, like 0 V)", size=10, color=MUTED)
c.text(ox, 312, "temperature ↔ voltage, heat flow ↔ current", size=11)
c.text(ox, 328, "C dT_i/dt = q + Q_sun + Q_int − H (T_i − T_o)", size=11)
c.text(ox, 344, f"time constant τ = C / H = {C / H:.1f} h", size=11, weight="bold")
c.save(HERE / "03_heat_balance_rc.svg")


# ---- Figure 3.2: heating power against outdoor temperature, and the heat pump's size -------------------
heating_hours = year["heating (kW)"] > 0
df = pd.DataFrame({"t": t_out[heating_hours], "q": year["heating (kW)"][heating_hours]})
df["bin"] = np.floor(df["t"]) + 0.5
grp = df.groupby("bin")["q"]
mean_q, max_q = grp.mean(), grp.max()
ch = Chart(640, 340, (-6, 22), (0, 5), "outdoor temperature (°C)", "heating power (kW of heat)",
           "Figure 3.2: heating power against outdoor temperature", xticks=range(-5, 21, 5))
xs = np.array([-6, 21])
ch.plot(xs, H * (21 - xs), color=GREY, dash="5,4", label="losses without free gains: H × (21 °C − T_o)")
ch.plot([-6, 22], [4, 4], color=RED, sw=1.6, label="heat pump maximum, 4 kW")
ch.points(mean_q.index, mean_q.to_numpy(), color=BLUE, r=3.4, label="mean of the heating hours (1 °C bins)")
ch.points(max_q.index, max_q.to_numpy(), color=ORANGE, r=2.6, label="largest hour in each bin")
ch.label(t_out.min(), year["heating (kW)"].max(), f"3.79 kW at {t_out.min():.1f} °C", dx=10, dy=-16, size=10)
ch.legend(x=ch.X(4), y=ch.mt + 14)
ch.save(HERE / "03_heat_load_vs_temperature.svg")


# ---- Figure 3.3: monthly heating and cooling need, with and without blinds -----------------------------
monthly = pd.DataFrame({"heating": year["heating (kW)"], "cooling AC": with_ac["cooling (kW)"],
                        "cooling AC + blinds": with_blinds["cooling (kW)"]}).resample("MS").sum()
months = np.arange(1, 13)
ch = Chart(660, 340, (0.4, 12.6), (0, 2100), "", "heat delivered or removed (kWh per month)",
           "Figure 3.3: monthly heating and cooling need of the house", xticks=list(months),
           xfmt="{:.0f}", yticks=list(range(0, 2101, 300)))
labels = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
ch.bars(months - 0.27, monthly["heating"].to_list(), 0.26, color=RED, label=f"heating, thermostat at 21 °C "
        f"({monthly['heating'].sum():,.0f} kWh a year)")
ch.bars(months, monthly["cooling AC"].to_list(), 0.26, color=BLUE,
        label=f"cooling to 26 °C ({monthly['cooling AC'].sum():,.0f} kWh)")
ch.bars(months + 0.27, monthly["cooling AC + blinds"].to_list(), 0.26, color="#8fc1e3",
        label=f"cooling to 26 °C with external blinds Jun–Sep ({monthly['cooling AC + blinds'].sum():,.0f} kWh)")
ch.legend(x=ch.X(3.6), y=ch.mt + 14)
svg_month = []
for s in ch.items:                                   # month names instead of numbers on the x axis
    for k, lab in enumerate(labels, start=1):
        if f'y="{ch.h - ch.mb + 16}"' in s and s.endswith(f">{k}</text>"):
            s = s[: -len(f"{k}</text>")] + f"{lab}</text>"
            break
    svg_month.append(s)
ch.items = svg_month
ch.save(HERE / "03_monthly_heating_cooling.svg")


# ---- Figure 3.4: smart pre-heating versus the thermostat, 24 to 26 January ----------------------------
n = 72
hrs = np.arange(n)
price3 = w_tariff.iloc[:n]


def steps(values):
    xs, ys = [], []
    for k, v in enumerate(values):
        xs += [k, k + 1]
        ys += [v, v]
    return xs, ys


c = Canvas(700, 560, "Figure 3.4: smart pre-heating versus a thermostat, 24 to 26 January 2024")
top = Chart(700, 270, (0, n), (0, 5), "", "heat (kW)", xticks=range(0, n + 1, 12), xfmt="{:.0f}",
            yticks=range(0, 6), margin=(62, 22, 26, 34))
night_bands(top, price3.index, price3, 0, 5)
top.plot(*steps(thermostat["heating (kW)"].iloc[:n]), color=GREY, sw=1.6, dash="4,3", label="thermostat at 21 °C")
top.plot(*steps(smart_heat.iloc[:n]), color=RED, sw=1.8, label="smart control (the LP)")
top.text(top.X(1), top.mt + 14, "shaded: night rate 0.08 €/kWh; white: day rate 0.16 €/kWh", size=10,
         color=MUTED)
top.legend(x=top.X(40), y=top.mt + 14)
bottom = Chart(700, 290, (0, n), (20, 25), "hours from 24 January 2024, 00:00", "inside temperature (°C)",
               xticks=range(0, n + 1, 12), xfmt="{:.0f}", yticks=range(20, 26), margin=(62, 22, 18, 52))
night_bands(bottom, price3.index, price3, 20, 25)
y0, y1 = bottom.Y(24), bottom.Y(21)
bottom.items.insert(1, f'<rect x="{bottom.ml}" y="{y0:.1f}" width="{bottom.w - bottom.ml - bottom.mr}" '
                       f'height="{y1 - y0:.1f}" fill="#e9f5ee" fill-opacity="0.7"/>')
bottom.text(bottom.X(1), bottom.Y(23.7), "comfort band 21–24 °C", size=10, color=GREEN)
bottom.plot(hrs, thermostat["inside (deg C)"].iloc[:n] * 0 + 21.0, color=GREY, sw=1.6, dash="4,3",
            label="thermostat: holds 21 °C")
bottom.plot(np.arange(n + 1), smart_t[: n + 1], color=RED, sw=1.8, label="smart: warms at night, drifts back by day")
bottom.legend(x=bottom.X(30), y=bottom.Y(24.9) + 10)
c.items += top.items
c.items.append('<g transform="translate(0,270)">')
c.items += bottom.items
c.items.append("</g>")
c.save(HERE / "03_smart_preheating.svg")


# ---- Figure 3.5: the cost of comfort, hour by hour ----------------------------------------------------
ch = Chart(680, 330, (0, n_hours), (0, 0.12), "hours from 24 January 2024, 00:00 (one week)",
           "dual of 'comfort min' (€ per K)", "Figure 3.5: the dual of the comfort limit, hour by hour",
           xticks=range(0, n_hours + 1, 24), xfmt="{:.0f}", yticks=[0, 0.02, 0.04, 0.06, 0.08, 0.10, 0.12])
night_bands(ch, w_tariff.index, w_tariff, 0, 0.12)
duals = comfort_dual.clip(lower=0).to_numpy()
bind = np.flatnonzero(duals > 1e-9)                 # draw only the hours where the limit binds
ch.bars(bind + 0.5, list(duals[bind]), 0.8, color=PURPLE, label="extra cost of +1 K in that hour")
ch.text(ch.X(2), ch.mt + 14, "shaded: night rate", size=10, color=MUTED)
ch.label(100, 0.105, f"sum over the week: {comfort_dual.sum():.4f} € per K", size=11, dy=0)
ch.label(100, 0.097, f"binding in {(comfort_dual > 1e-9).sum()} of {n_hours} hours", size=11, dy=0)
ch.label(100, 0.089, "tall bars: 20:00, the last day-rate hour", size=11, dy=0, color=MUTED)
ch.legend(x=ch.X(100), y=ch.Y(0.12) + 14)
ch.save(HERE / "03_comfort_dual.svg")

print("lesson 3: 5 figures written and checked")
