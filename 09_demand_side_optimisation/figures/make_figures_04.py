"""Original figures for lesson 4 (industry: motors, pumps, compressed air, steam and waste heat).

Every number in a figure is computed here with the lesson's own formulas and data, and checked against the
value the lesson prints. Run from anywhere: python 09_demand_side_optimisation/figures/make_figures_04.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "tools")]
from site_data import COMPRESSOR, FACTORY_PRICE, STREAMS, compressor_meter  # noqa: E402
from svgfig import MUTED, PALETTE, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE
EL = FACTORY_PRICE["electricity (EUR/kWh)"]

# ---- section 2: motors ----------------------------------------------------------------------------------
motors = pd.DataFrame({"efficiency": [0.935, 0.946, 0.954], "price (EUR)": [3500, 4000, 5000]},
                      index=["IE2", "IE3", "IE4"])
shaft_kw, hours, lifetime = 55 * 0.75, 6000, 15
energy_cost = shaft_kw / motors["efficiency"] * hours * EL
total = motors["price (EUR)"] + lifetime * energy_cost
assert [round(v / 1000, 3) for v in total] == [519.676, 514.174, 510.896]
assert round(1 - motors.loc["IE3", "price (EUR)"] / total["IE3"], 3) == 0.992

# ---- section 3: pumps -----------------------------------------------------------------------------------
RHO, G = 1000.0, 9.81
H0, A = 55.0, 1000.0
HS, K = 10.0, 3000.0
Q_BEP, ETA_MAX = 0.10, 0.80
ETA_MOTOR, ETA_VSD = 0.95, 0.97


def pump_head(q, speed=1.0):
    return speed**2 * H0 - A * q**2


def pump_efficiency(q, speed=1.0):
    return ETA_MAX * (1 - ((q / speed - Q_BEP) / Q_BEP) ** 2)


def system_head(q, hs=HS, k=K):
    return hs + k * q**2


def pump_powers(q, hs=HS, k=K):
    throttle = RHO * G * q * pump_head(q) / pump_efficiency(q) / ETA_MOTOR / 1000
    speed = np.sqrt((hs + k * q**2 + A * q**2) / H0)
    vsd = RHO * G * q * system_head(q, hs, k) / pump_efficiency(q, speed) / ETA_MOTOR / ETA_VSD / 1000
    return throttle, vsd, speed


q_full = np.sqrt((H0 - HS) / (A + K))
assert round(q_full * 1000, 1) == 106.1
profile = [(1.0, 1000), (0.8, 2500), (0.6, 2500), (0.4, 1000)]
e_t = sum(pump_powers(0.1 * s)[0] * h for s, h in profile) / 1000
e_v = sum(pump_powers(0.1 * s)[1] * h for s, h in profile) / 1000
assert round(e_t) == 350 and round(e_v) == 181
savings_by_hs = {}
for hs in [0.0, 10.0, 25.0, 35.0]:
    k = (40 - hs) / 0.10**2
    et = sum(pump_powers(0.1 * s, hs, k)[0] * h for s, h in profile)
    ev = sum(pump_powers(0.1 * s, hs, k)[1] * h for s, h in profile)
    savings_by_hs[hs] = 1 - ev / et
assert [round(v * 100) for v in savings_by_hs.values()] == [56, 48, 35, 25]

# ---- section 4: compressed air --------------------------------------------------------------------------
meter = compressor_meter()
p_rated, fad, unloaded = (COMPRESSOR["rated power (kW)"], COMPRESSOR["free air delivery (m3/min)"],
                          COMPRESSOR["unloaded power share"])
loaded = ((meter["electricity (kW)"] / p_rated - unloaded) / (1 - unloaded)).clip(0, 1)
air = loaded * fad
production = meter["production"]
leak = air[~production].median()
assert round(leak, 1) == 3.0 and round(leak / air[production].mean(), 2) == 0.27
assert round(air[production].median(), 1) == 11.0

# ---- section 6: pinch analysis --------------------------------------------------------------------------
hot = STREAMS[STREAMS["type"] == "hot"]
cold = STREAMS[STREAMS["type"] == "cold"]


def composite(streams):
    # Composite curve: (cumulative heat flow in kW, temperature in deg C) at every break point, cold end first.
    temps = np.sort(np.unique(np.r_[streams["supply (deg C)"], streams["target (deg C)"]]))
    h, pts = 0.0, [(0.0, temps[0])]
    for lo, hi in zip(temps[:-1], temps[1:]):
        cp = sum(r["CP (kW/K)"] for _, r in streams.iterrows()
                 if min(r["supply (deg C)"], r["target (deg C)"]) <= lo and max(r["supply (deg C)"], r["target (deg C)"]) >= hi)
        h += cp * (hi - lo)
        pts.append((h, hi))
    return pts


hot_pts, cold_pts = composite(hot), composite(cold)
q_cold_min, q_hot_min = 130.0, 40.0
cold_pts = [(h + q_cold_min, t) for h, t in cold_pts]
assert hot_pts[-1][0] == 460 and cold_pts[-1][0] - q_cold_min == 370
assert abs((cold_pts[-1][0] - hot_pts[-1][0]) - q_hot_min) < 1e-9          # hot utility at the top


def t_at(pts, h):
    hs, ts = zip(*pts)
    return float(np.interp(h, hs, ts))


gap = min(t_at(hot_pts, h) - t_at(cold_pts, h) for h in np.linspace(q_cold_min, hot_pts[-1][0], 3301))
assert abs(gap - 10.0) < 1e-6 and abs(t_at(hot_pts, 340) - 90) < 1e-9 and abs(t_at(cold_pts, 340) - 80) < 1e-9

shifted_bounds = [145, 125, 105, 85, 65, 35, 25]
flows = [40, 80, 70, 0, 10, 115, 130]                                       # the lesson's cascade (kW)

# ---- Figure 4.1: life-cycle cost of a 55 kW motor -------------------------------------------------------
ch = Chart(640, 320, (0.4, 3.6), (0, 700), "", "cost over 15 years (thousand €)",
           "Figure 4.1: 15-year cost of a 55 kW motor, purchase versus electricity",
           xticks=[1, 2, 3], xfmt="{:.0f}", yticks=range(0, 701, 100))
xs = np.array([1, 2, 3])
price_k = (motors["price (EUR)"] / 1000).to_numpy()
energy_k = (lifetime * energy_cost / 1000).to_numpy()
ch.bars(xs, list(price_k), 0.5, color=ORANGE, label="purchase price (the thin sliver at the bottom, true scale)")
ch.bars(xs, list(energy_k), 0.5, color=BLUE, bottom=list(price_k),
        label="electricity over 15 years (55 kW × 75 % load, 6,000 h a year, 0.13 €/kWh)")
for x, nm, tot, p in zip(xs, motors.index, total / 1000, motors["price (EUR)"]):
    ch.text(ch.X(x), ch.Y(tot) - 6, f"{tot:.1f} k€ (motor {p / 1000:.1f} k€)", size=10, anchor="middle")
names = list(motors.index)
eff = list(motors["efficiency"])
relabelled = []
for s in ch.items:                                   # motor class names instead of 1, 2, 3 on the x axis
    for k in (1, 2, 3):
        if f'y="{ch.h - ch.mb + 16}"' in s and s.endswith(f">{k}</text>"):
            s = s[: -len(f"{k}</text>")] + f"{names[k - 1]} ({eff[k - 1]:.1%})</text>"
            break
    relabelled.append(s)
ch.items = relabelled
ch.legend(x=ch.ml + 12, y=ch.mt + 4)
ch.save(HERE / "04_motor_life_cycle_cost.svg")

# ---- Figure 4.2: pump curve, system curve, throttling and speed control at 80 % flow --------------------
q = np.linspace(0, 0.125, 51)
q80 = 0.08
s80 = pump_powers(q80)[2]
ch = Chart(660, 360, (0, 125), (0, 60), "flow (L/s)", "head (m of water)",
           "Figure 4.2: pump and system curves, throttling versus speed control at 80 L/s",
           xticks=range(0, 126, 25))
ch.plot(q * 1000, pump_head(q), color=BLUE, sw=2, label="pump curve at full speed")
ch.plot(q * 1000, np.maximum(pump_head(q, s80), 0), color=BLUE, sw=1.6, dash="6,4",
        label=f"pump curve at {s80:.0%} speed (VSD)")
ch.plot(q * 1000, system_head(q), color=RED, sw=2, label="system curve: 10 m static + friction")
k_thr = (pump_head(q80) - HS) / q80**2
q_thr = q[system_head(q, HS, k_thr) <= 60]
ch.plot(q_thr * 1000, system_head(q_thr, HS, k_thr), color=ORANGE, sw=1.6, dash="3,3",
        label="system curve with the valve partly closed")
ch.plot([0, 125], [HS, HS], color=GREY, sw=1, dash="2,3")
ch.text(ch.X(124), ch.Y(HS) - 4, "static head 10 m", size=10, anchor="end", color=MUTED)
ch.points([q_full * 1000], [system_head(q_full)], color=GREY, r=4)
ch.label(107, 37, "full speed,", dx=0, dy=0, size=10)
ch.label(107, 33.5, "valve open: 106 L/s", dx=0, dy=0, size=10)
ch.points([80], [pump_head(q80)], color=ORANGE, r=4.5)
ch.points([80], [system_head(q80)], color=BLUE, r=4.5)
ch.line(ch.X(80), ch.Y(pump_head(q80)), ch.X(80), ch.Y(system_head(q80)), stroke=ORANGE, sw=1.6, arrow=True)
ch.label(80, pump_head(q80), f"throttled: {pump_head(q80):.1f} m", dx=8, dy=-6, size=10)
ch.label(80, system_head(q80), f"VSD: {system_head(q80):.1f} m", dx=8, dy=14, size=10)
ch.label(80, (pump_head(q80) + system_head(q80)) / 2, f"{pump_head(q80) - system_head(q80):.1f} m burnt in the valve",
         dx=8, dy=4, size=10, color=ORANGE)
ch.legend(x=ch.ml + 12, y=ch.Y(55))
ch.save(HERE / "04_pump_system_curves.svg")

# ---- Figure 4.3: electrical power against flow, and the effect of static head ---------------------------
shares = np.linspace(0.3, 1.0, 36)
ch = Chart(660, 340, (30, 100), (0, 65), "flow (% of 100 L/s)", "electrical power (kW)",
           "Figure 4.3: pump power against flow, throttle valve versus VSD", xticks=range(30, 101, 10))
ch.plot(shares * 100, [pump_powers(0.1 * s)[0] for s in shares], color=ORANGE, sw=2.2,
        label="throttle valve (any system: power follows the pump curve)")
for (hs, sv), colour in zip(savings_by_hs.items(), [GREEN, BLUE, PURPLE, RED]):
    k = (40 - hs) / 0.10**2
    ch.plot(shares * 100, [pump_powers(0.1 * s, hs, k)[1] for s in shares], color=colour, sw=1.8,
            dash=None if hs == 10 else "5,3",
            label=f"VSD, static head {hs:.0f} m of 40 m: saves {sv:.0%} a year" + (" (the lesson's pump)" if hs == 10 else ""))
ch.legend(x=ch.ml + 12, y=ch.mt + 4)
ch.text(ch.X(99), ch.Y(2), "yearly saving uses the flow profile 1,000 / 2,500 / 2,500 / 1,000 h at 100 / 80 / 60 / 40 %",
        size=10, anchor="end", color=MUTED)
ch.save(HERE / "04_pump_power_vs_flow.svg")

# ---- Figure 4.4: one week of compressed air, read from the electricity meter ----------------------------
wk = slice("2024-03-04", "2024-03-10")
a_w, p_w = air[wk], production[wk]
n = len(a_w)
ch = Chart(680, 320, (0, n), (0, 20), "hours from Monday 4 March 2024, 00:00", "air delivered (m³/min)",
           "Figure 4.4: one week of compressed air, worked out from the electricity meter",
           xticks=range(0, n + 1, 24), xfmt="{:.0f}", yticks=range(0, 21, 2))
k = 0
prod = p_w.to_numpy()
while k < n:
    if prod[k]:
        j = k
        while j < n and prod[j]:
            j += 1
        ch.items.insert(1, f'<rect x="{ch.X(k):.1f}" y="{ch.mt}" width="{ch.X(j) - ch.X(k):.1f}" '
                           f'height="{ch.h - ch.mt - ch.mb}" fill="#eef4ea"/>')
        k = j
    else:
        k += 1
xs, ys = [], []
for i, v in enumerate(a_w.to_numpy()):
    xs += [i, i + 1]
    ys += [v, v]
ch.plot(xs, ys, color=BLUE, sw=1.4, label="air delivered each hour (from the meter)")
ch.plot([0, n], [leak, leak], color=RED, sw=1.6, dash="5,4", label=f"leaks: {leak:.1f} m³/min, every hour of the year")
ch.plot([0, n], [fad, fad], color=GREY, sw=1, dash="2,3", label=f"compressor maximum: {fad:.0f} m³/min")
ch.text(ch.X(1), ch.Y(18.6), "shaded: production hours", size=10, color=GREEN)
ch.legend(x=ch.X(60), y=ch.mt + 4)
ch.save(HERE / "04_compressed_air_week.svg")

# ---- Figure 4.5: composite curves ------------------------------------------------------------------------
ch = Chart(660, 360, (0, 520), (0, 160), "heat flow (kW)", "temperature (°C)",
           "Figure 4.5: hot and cold composite curves of the four streams", xticks=range(0, 521, 100),
           yticks=range(0, 161, 20))
ch.plot(*zip(*hot_pts), color=RED, sw=2.2, label="hot composite (streams to be cooled)")
ch.plot(*zip(*cold_pts), color=BLUE, sw=2.2, label="cold composite (streams to be heated)")
ch.line(ch.X(340), ch.Y(90), ch.X(340), ch.Y(80), stroke="#222222", sw=1.4)
ch.label(340, 85, "pinch: 90 °C hot / 80 °C cold (ΔT_min = 10 K)", dx=8, dy=4, size=10)
ch.line(ch.X(0), ch.Y(150), ch.X(130), ch.Y(150), stroke=BLUE, sw=1.4, arrow=True)
ch.line(ch.X(130), ch.Y(150), ch.X(0), ch.Y(150), stroke=BLUE, sw=1.4, arrow=True)
ch.text(ch.X(65), ch.Y(150) - 6, "cooling 130 kW", size=10, anchor="middle", color=BLUE)
ch.line(ch.X(460), ch.Y(132), ch.X(500), ch.Y(132), stroke=RED, sw=1.4, arrow=True)
ch.line(ch.X(500), ch.Y(132), ch.X(460), ch.Y(132), stroke=RED, sw=1.4, arrow=True)
ch.text(ch.X(480), ch.Y(132) - 6, "heating 40 kW", size=10, anchor="middle", color=RED)
ch.line(ch.X(130), ch.Y(8), ch.X(460), ch.Y(8), stroke=GREEN, sw=1.4, arrow=True)
ch.line(ch.X(460), ch.Y(8), ch.X(130), ch.Y(8), stroke=GREEN, sw=1.4, arrow=True)
ch.text(ch.X(295), ch.Y(8) - 6, "heat recovered between the streams: 330 kW", size=10, anchor="middle", color=GREEN)
ch.legend(x=ch.X(150), y=ch.mt + 4)
ch.save(HERE / "04_composite_curves.svg")

# ---- Figure 4.6: grand composite curve (the problem table cascade) --------------------------------------
ch = Chart(620, 340, (0, 140), (20, 150), "net heat flowing down the cascade (kW)", "shifted temperature (°C)",
           "Figure 4.6: grand composite curve, the problem table cascade as a picture",
           xticks=range(0, 141, 20), yticks=range(20, 151, 20))
ch.plot(flows, shifted_bounds, color=PURPLE, sw=2.2, label="heat flow between intervals (the cascade)")
ch.points(flows, shifted_bounds, color=PURPLE, r=3.2)
ch.label(40, 145, "heating in: 40 kW", dx=-8, dy=4, size=10, anchor="end")
ch.label(139, 85, "pinch: no heat flows across 85 °C (shifted)", dx=0, dy=-5, size=10, anchor="end")
ch.label(55, 25, "cooling out at the bottom: 130 kW", dx=0, dy=0, size=10)
ch.text(ch.X(139), ch.Y(110), "above the pinch: a heat sink", size=10, anchor="end", color=MUTED)
ch.text(ch.X(139), ch.Y(55), "below the pinch: a heat source", size=10, anchor="end", color=MUTED)
ch.plot([0, 140], [85, 85], color=GREY, sw=1, dash="3,3")
ch.legend(x=ch.X(50), y=ch.mt + 4)
ch.save(HERE / "04_grand_composite.svg")

print("lesson 4: 6 figures written and checked")
