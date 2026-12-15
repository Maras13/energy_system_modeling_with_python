"""Original figures for lesson 1 (thermodynamics for energy work).

Every number in a figure is computed here with the lesson's own formulas and data, and checked against the
value the lesson prints. Run from anywhere: python 09_demand_side_optimisation/figures/make_figures_01.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "tools")]
from site_data import KELVIN, WATER_HEAT_CAPACITY, temperature  # noqa: E402
from svgfig import MUTED, PALETTE, Canvas, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE


# ---- Figure 1.1: energy balance of the gas boiler -------------------------------------------------------
gas_in = 15_000.0                                    # kWh a year (lesson section 1)
flue, casing = 0.08 * gas_in, 0.02 * gas_in
useful = gas_in - flue - casing
assert useful == 13_500 and abs(useful + flue + casing - gas_in) < 1e-9

c = Canvas(720, 260, "Figure 1.1: energy balance of a gas boiler")
scale = 150 / gas_in                                 # px per kWh for the band widths
y0 = 40
c.rect(20, y0, 120, gas_in * scale, fill="#fbe3c4", stroke="none", rx=0)
c.text(80, y0 + gas_in * scale / 2 - 4, "gas in", size=13, anchor="middle", weight="bold")
c.text(80, y0 + gas_in * scale / 2 + 14, "15,000 kWh/yr", size=12, anchor="middle")
c.box(150, y0 - 10, 120, gas_in * scale + 20, "gas boiler", fill="#f4f8fc", size=13)
bands = [("useful heat", useful, BLUE, 0.90),
         ("flue-gas loss", flue, RED, 0.08),
         ("casing loss", casing, ORANGE, 0.02)]
yy = y0
for i, (name, q, col, share) in enumerate(bands):
    h = q * scale
    tip = 420 + 10 * i
    c.polygon([(270, yy), (tip, yy), (tip + 12, yy + h / 2), (tip, yy + h), (270, yy + h)], fill=col, stroke="none")
    c.text(tip + 22, yy + h / 2 + 4, f"{name}: {q:,.0f} kWh ({share:.0%})", size=12)
    yy += h + (14 if i < 2 else 0)
c.text(20, 236, "Energy in = energy out: 15,000 = 13,500 + 1,200 + 300 kWh a year. Efficiency = useful / in = 90 %.",
       size=12, color=MUTED)
c.save(HERE / "01_boiler_energy_balance.svg")


# ---- Figure 1.2: a hot-water tank cooling down: exact solution and one-hour Euler steps -----------------
UA, mass, t_room, t_start = 2.0, 300.0, 20.0, 55.0
tau_h = mass * WATER_HEAT_CAPACITY * 1000 / UA / 3600
hours = np.arange(0, 49)
exact = t_room + (t_start - t_room) * np.exp(-hours / tau_h)
euler = [t_start]
for _ in hours[1:]:
    euler.append(euler[-1] - UA * (euler[-1] - t_room) / 1000 / (mass * WATER_HEAT_CAPACITY / 3600))
euler = np.array(euler)
assert round(tau_h) == 174 and round(exact[24], 2) == 50.50 and round(euler[24], 2) == 50.49
assert np.max(np.abs(exact - euler)) < 0.05

ch = Chart(640, 320, (0, 48), (45, 56), "time since the tank was heated (h)", "water temperature (°C)",
           "Figure 1.2: a 300 L hot-water tank cooling down", xticks=range(0, 49, 6))
ch.plot(hours, exact, color=BLUE, label="exact solution T(t) = 20 + 35·exp(−t/τ), τ = 174 h")
ch.points(hours[::3], euler[::3], color=RED, r=3.2, label="Euler method, 1-hour steps (every 3rd shown)")
ch.label(24, exact[24], f"after 24 h: {exact[24]:.2f} °C (Euler {euler[24]:.2f} °C)", dy=-12)
ch.label(1, 45.8, "UA = 2 W/K, room at 20 °C; the tank loses about 1.6 kWh in the first day", size=11, color=MUTED, dy=0)
ch.legend(x=ch.ml + 150, y=ch.mt + 16)
ch.save(HERE / "01_tank_cooling.svg")


# ---- Figure 1.3: a wall as thermal resistances in series ---------------------------------------------
LAMBDA = {"plaster": 0.70, "brick": 0.60, "mineral wool": 0.035}
layers = [("plaster", 0.02), ("brick", 0.25), ("mineral wool", 0.10)]
R = {"R_si (inside air film)": 0.13} | {f"{m} {d * 100:.0f} cm": d / LAMBDA[m] for m, d in layers} | \
    {"R_se (outside air film)": 0.04}
u_old = 1 / (0.13 + 0.02 / 0.70 + 0.25 / 0.60 + 0.04)
u_new = 1 / sum(R.values())
assert round(u_old, 2) == 1.63 and round(u_new, 2) == 0.29

c = Canvas(700, 330, "Figure 1.3: a wall as thermal resistances in series")
c.text(20, 18, "Cross-section (inside → outside, not to scale)", size=13, weight="bold")
x, widths = 60, {"plaster": 14, "brick": 150, "mineral wool": 70}
fills = {"plaster": "#efe6d8", "brick": "#d9826b", "mineral wool": "#f3dd6e"}
c.text(40, 100, "inside", size=12, anchor="end")
c.text(40, 116, "20 °C", size=12, anchor="end", color=MUTED)
for m, d in layers:
    c.rect(x, 50, widths[m], 120, fill=fills[m], rx=0)
    c.text(x + widths[m] / 2, 188, f"{m}", size=11, anchor="middle")
    c.text(x + widths[m] / 2, 202, f"{d * 100:.0f} cm, λ = {LAMBDA[m]}", size=10, anchor="middle", color=MUTED)
    x += widths[m]
c.text(x + 10, 100, "outside", size=12)
c.text(x + 10, 116, "0 °C", size=12, color=MUTED)
c.line(62, 40, x - 2, 40, stroke=RED, sw=2, arrow=True)
c.text(x + 6, 44, "heat flow", size=11, color=RED)

c.text(20, 238, "Equivalent circuit: resistances add up, like resistors in series (EE-1)", size=13, weight="bold")
x = 30
c.line(10, 275, 30, 275)
for name, r in R.items():
    w = 40 + 18 * min(r, 3.0) ** 0.9
    c.rect(x, 263, w, 24, fill="#f4f8fc", rx=2)
    c.text(x + w / 2, 280, f"{r:.3f}", size=11, anchor="middle")
    c.text(x + w / 2, 304, name.replace(" (inside air film)", "").replace(" (outside air film)", ""), size=10,
           anchor="middle", color=MUTED)
    c.line(x + w, 275, x + w + 14, 275)
    x += w + 14
c.text(x + 4, 279, "m²K/W", size=11, color=MUTED)
c.text(420, 60, f"Total R = {sum(R.values()):.2f} m²K/W", size=12)
c.text(420, 80, f"U = 1 / R = {u_new:.2f} W/m²K", size=12, weight="bold")
c.text(420, 108, f"Without the mineral wool:", size=12, color=MUTED)
c.text(420, 126, f"R = {1 / u_old:.2f} m²K/W, U = {u_old:.2f} W/m²K", size=12, color=MUTED)
c.text(420, 152, "The wool carries 82 % of the total resistance:", size=12)
c.text(420, 170, "the largest resistance decides the flow.", size=12)
assert abs(R["mineral wool 10 cm"] / sum(R.values()) - 0.82) < 0.01
c.save(HERE / "01_wall_resistances.svg")


# ---- Figure 1.4: the Carnot limit and real power plants --------------------------------------------
def carnot(t_hot_c, t_cold_c=25.0):
    return 1 - (t_cold_c + KELVIN) / (np.asarray(t_hot_c, float) + KELVIN)


plants = {"nuclear (steam)": (285, 0.33), "coal (steam)": (600, 0.42), "gas combined cycle": (1400, 0.58)}
limits = {k: float(carnot(t)) for k, (t, _) in plants.items()}
assert [round(v, 2) for v in limits.values()] == [0.47, 0.66, 0.82]

t = np.linspace(50, 1600, 80)
ch = Chart(640, 330, (0, 1600), (0, 100), "temperature of the hot source (°C)", "efficiency (%)",
           "Figure 1.4: Carnot limit and typical power-plant efficiencies", xticks=range(0, 1601, 200))
ch.plot(t, 100 * carnot(t), color=BLUE, label="Carnot limit, cold sink at 25 °C")
for (name, (th, eta)), off in zip(plants.items(), [(8, 14), (8, 16), (-8, 16)]):
    ch.points([th], [100 * eta], color=RED)
    ch.line(ch.X(th), ch.Y(100 * eta), ch.X(th), ch.Y(100 * limits[name]), stroke=MUTED, sw=1, dash="3,3")
    ch.label(th, 100 * eta, f"{name}: {eta:.0%} of {limits[name]:.0%} possible", dx=off[0], dy=off[1],
             anchor="start" if off[0] > 0 else "end")
ch.points([], [], color=RED, label="typical real plant (rounded values from the lesson)")
ch.legend(x=ch.X(780), y=ch.Y(16))
ch.save(HERE / "01_carnot_limit.svg")


# ---- Figure 1.5: the vapour-compression heat pump ---------------------------------------------------
c = Canvas(710, 340, "Figure 1.5: how a vapour-compression heat pump works")
c.box(250, 30, 180, 56, "condenser", fill="#fde3e3", sub="refrigerant condenses, e.g. 40 °C")
c.box(250, 250, 180, 56, "evaporator", fill="#e3effb", sub="refrigerant evaporates, e.g. −5 °C")
c.box(520, 140, 130, 56, "compressor", fill="#f4f8fc", sub="raises the pressure")
c.box(40, 140, 150, 56, "expansion valve", fill="#f4f8fc", sub="lowers the pressure")
c.polyline([(430, 278), (585, 278), (585, 198)], stroke="#222222", arrow=True)
c.polyline([(585, 140), (585, 58), (432, 58)], stroke="#222222", arrow=True)
c.polyline([(250, 58), (115, 58), (115, 138)], stroke="#222222", arrow=True)
c.polyline([(115, 196), (115, 278), (248, 278)], stroke="#222222", arrow=True)
c.text(600, 252, "cool gas", size=11, color=MUTED)
c.text(600, 100, "hot gas", size=11, color=MUTED)
c.text(125, 100, "warm liquid", size=11, color=MUTED)
c.text(125, 240, "cold liquid + vapour", size=11, color=MUTED)
c.line(340, 30, 340, 8, stroke=RED, sw=2.4, arrow=True)
c.text(350, 18, "Q_h: heat to the house (heating water)", size=12, color=RED, weight="bold")
c.line(340, 334, 340, 308, stroke=BLUE, sw=2.4, arrow=True)
c.text(350, 330, "Q_c: heat taken from the outdoor air", size=12, color=BLUE, weight="bold")
c.line(700, 168, 654, 168, stroke=ORANGE, sw=2.4, arrow=True)
c.text(594, 222, "W: electricity in", size=12, color=ORANGE, weight="bold")
c.text(250, 150, "Energy balance:  Q_h = Q_c + W", size=13, weight="bold")
c.text(250, 172, "COP = Q_h / W  (> 1, because Q_c is free)", size=12)
c.text(250, 192, "Carnot limit: COP ≤ T_h / (T_h − T_c), in K", size=12, color=MUTED)
c.save(HERE / "01_heat_pump_cycle.svg")


# ---- Figure 1.6: heat pump COP against outdoor temperature ------------------------------------------
def cop(t_out, t_supply, share=0.45):
    th = t_supply + KELVIN
    return share * th / (th - (np.asarray(t_out, float) + KELVIN))


outdoor = temperature(2024)
daily = outdoor.resample("D").transform("mean")
heat = (18 - outdoor).clip(lower=0).where(daily <= 15, 0)
seasonal = {ts: heat.sum() / (heat / pd.Series(cop(outdoor, ts), index=outdoor.index)).sum() for ts in (35, 55)}
coldest = float(outdoor[heat > 0].min())
assert round(seasonal[35], 2) == 4.76 and round(seasonal[55], 2) == 3.01
assert round(float(cop(coldest, 35)), 2) == 3.63 and round(float(cop(coldest, 55)), 2) == 2.54

to = np.linspace(-10, 15, 51)
ch = Chart(640, 330, (-10, 15), (0, 9), "outdoor temperature (°C)", "COP (heat / electricity)",
           "Figure 1.6: heat pump COP falls as the temperature lift grows", xticks=range(-10, 16, 5))
ch.plot(to, cop(to, 35), color=GREEN, label="floor heating, water at 35 °C")
ch.plot(to, cop(to, 55), color=PURPLE, label="radiators, water at 55 °C")
ch.plot(to, 1 + 0 * to, color=GREY, dash="5,4", label="electric resistance heater (COP = 1)")
ch.line(ch.X(coldest), ch.Y(0), ch.X(coldest), ch.Y(6.6), stroke=MUTED, sw=1, dash="3,3")
ch.label(coldest, 5.4, f"coldest heating hour of 2024: {coldest:.1f} °C", size=10, color=MUTED)
ch.label(coldest, float(cop(coldest, 35)), f"{float(cop(coldest, 35)):.2f}", dx=-30, dy=-4, size=10)
ch.label(coldest, float(cop(coldest, 55)), f"{float(cop(coldest, 55)):.2f}", dx=-30, dy=-4, size=10)
ch.label(-9.5, 0.45, "Model: COP = 0.45 × Carnot COP (an assumption of the lesson, not a product curve)",
         size=10, color=MUTED, dy=0)
ch.legend(x=ch.X(-9.6), y=ch.Y(8.7))
ch.save(HERE / "01_heat_pump_cop.svg")


# ---- Figure 1.7: energy and exergy efficiency of three heaters ---------------------------------------
T_AMB, T_SUP, heat_needed = 0.0, 55.0, 100.0
exergy_out = heat_needed * float(carnot(T_SUP, T_AMB))
inputs = {"gas boiler\n(90 %)": heat_needed / 0.9, "electric heater\n(COP 1)": heat_needed / 1.0,
          "heat pump\n(COP 3)": heat_needed / 3.0}
energy_eff = {k: heat_needed / v for k, v in inputs.items()}
exergy_eff = {k: exergy_out / v for k, v in inputs.items()}
assert round(exergy_out, 1) == 16.8
assert [round(v, 2) for v in exergy_eff.values()] == [0.15, 0.17, 0.50]

ch = Chart(640, 330, (-0.6, 2.6), (0, 320), "", "efficiency (%)",
           "Figure 1.7: energy efficiency versus exergy efficiency", xticks=[], yticks=range(0, 321, 50))
xs = np.arange(3)
ch.bars(xs - 0.18, [100 * v for v in energy_eff.values()], 0.34, color=BLUE, label="energy efficiency (heat out / energy in)")
ch.bars(xs + 0.18, [100 * v for v in exergy_eff.values()], 0.34, color=RED, label="exergy efficiency (exergy out / exergy in)")
for x, name in zip(xs, inputs):
    for i, s in enumerate(name.split("\n")):
        ch.text(ch.X(x), ch.h - ch.mb + 16 + 14 * i, s, size=11, anchor="middle")
    ch.label(x - 0.18, 100 * list(energy_eff.values())[x], f"{100 * list(energy_eff.values())[x]:.0f}", dx=0, dy=-4,
             anchor="middle", size=10)
    ch.label(x + 0.18, 100 * list(exergy_eff.values())[x], f"{100 * list(exergy_eff.values())[x]:.0f}", dx=0, dy=-4,
             anchor="middle", size=10)
ch.label(-0.55, 312, "100 kWh of heat at 55 °C on a 0 °C day hold only 16.8 kWh of exergy", size=11, color=MUTED, dy=0)
ch.legend(x=ch.ml + 12, y=ch.Y(280))
ch.save(HERE / "01_energy_vs_exergy.svg")

print("lesson 1: 7 figures written and checked")
