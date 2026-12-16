"""Original figures for EE-2.2 (active, reactive and complex power).

Every number in a figure is computed here with the lesson's own code (instantaneous power, S = V I*, power factor
correction, complex power balance, power transfer) and checked against the value the lesson prints.
Run from anywhere:  python 00_foundations/figures/make_figures_04.py   (under a second)
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from svgfig import INK, MUTED, PALETTE, Canvas, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE
f = 50.0
omega = 2 * np.pi * f

# ---- the lesson's numbers (copied from 04_ee2_2_active_reactive_complex_power.ipynb) --------------------------
R, L = 10.0, 0.05
Z = R + 1j * omega * L
V = 230 + 0j
I = V / Z
t = np.linspace(0, 1 / f, 100_000, endpoint=False)
v = np.sqrt(2) * abs(V) * np.cos(omega * t)
i = np.sqrt(2) * abs(I) * np.cos(omega * t + np.angle(I))
p = v * i
assert (round(p.min()), round(p.max()), round(100 * (p < 0).mean())) == (-1315, 4367, 32)
assert round(p.mean(), 1) == 1525.6

S = V * np.conj(I)
P, Q = S.real, S.imag
assert (round(P, 1), round(Q, 1), round(abs(S), 1), round(P / abs(S), 3)) == (1525.6, 2396.5, 2840.9, 0.537)
phi = np.degrees(np.arctan2(Q, P))
assert round(phi, 1) == 57.5

pfc = {}
for pf_target in (0.95, 1.00):
    Q_C = Q - P * np.tan(np.arccos(pf_target))
    C = Q_C / (abs(V) ** 2 * omega)
    I_new = V / (1 / (1 / Z + 1j * omega * C))
    pfc[pf_target] = (C, abs(I_new))
assert round(pfc[0.95][0] * 1e6, 1) == 114.0 and round(pfc[1.0][0] * 1e6, 1) == 144.2
assert round(pfc[0.95][1], 2) == 6.98 and round(pfc[1.0][1], 2) == 6.63
Q95 = P * np.tan(np.arccos(0.95))

Z_line, Z_load = 0.5 + 2j, 20 + 10j
I_ser = 230 / (Z_line + Z_load)
S_source = 230 * np.conj(I_ser)
S_line, S_load = abs(I_ser) ** 2 * Z_line, abs(I_ser) ** 2 * Z_load
assert np.isclose(S_source, S_line + S_load)
assert [round(x, 1) for x in (S_source.real, S_source.imag, S_line.real, S_line.imag, S_load.real, S_load.imag)] == \
       [1921.9, 1125.0, 46.9, 187.5, 1875.1, 937.5]

V_mag, X = 220e3, 40.0
table = []
for delta_deg in (5, 10, 20, 30, 60, 90):
    d = np.radians(delta_deg)
    V1, V2 = V_mag * np.exp(1j * d), V_mag + 0j
    S12 = V1 * np.conj((V1 - V2) / (1j * X))
    table.append((delta_deg, S12.real / 1e6, S12.imag / 1e6, V_mag**2 * d / X / 1e6))
assert [round(r[1], 2) for r in table] == [105.46, 210.11, 413.84, 605.00, 1047.89, 1210.00]
assert [round(100 * (r[3] - r[1]) / r[1], 2) for r in table] == [0.13, 0.51, 2.06, 4.72, 20.92, 57.08]


def combine(parts, width, height, title):
    c = Canvas(width, height, title)
    for part, dx, dy in parts:
        c.items.append(f'<g transform="translate({dx},{dy})">')
        c.items.extend(part.items)
        c.items.append("</g>")
    return c


# ---- Figure 4.1: instantaneous power ----------------------------------------------------------------------------
tm = np.linspace(0, 20, 81)
vv = np.sqrt(2) * abs(V) * np.cos(omega * tm / 1000)
ii = np.sqrt(2) * abs(I) * np.cos(omega * tm / 1000 + np.angle(I))
pp = vv * ii
ch = Chart(700, 360, (0, 20), (-2000, 5000), "time (ms)", "power (W)",
           "Figure 4.1: instantaneous power p(t) = v(t) · i(t) in the RL circuit", xticks=range(0, 21, 5),
           yticks=range(-2000, 5001, 1000), margin=(62, 20, 20, 48))
tf = np.linspace(0, 20, 2001)                         # fine grid only to locate the negative stretches
pf_ = np.sqrt(2) * abs(V) * np.cos(omega * tf / 1000) * np.sqrt(2) * abs(I) * np.cos(omega * tf / 1000 + np.angle(I))
neg = pf_ < 0
starts = np.flatnonzero(neg[1:] & ~neg[:-1]) + 1
ends = np.flatnonzero(~neg[1:] & neg[:-1]) + 1
for a0, a1 in zip(starts, ends):                       # shade where power flows back to the source
    xs = tf[a0:a1:10].tolist() + [tf[a1 - 1]]
    poly = [(ch.X(x), ch.Y(np.interp(x, tf, pf_))) for x in xs]
    poly = [(ch.X(tf[a0]), ch.Y(0))] + poly + [(ch.X(tf[a1 - 1]), ch.Y(0))]
    ch.polygon(poly, fill="#f6d3d8", stroke="none")
ch.plot(tm, vv * 5, color=BLUE, sw=1.2, dash="4,3", label="v(t) × 5 (shape only)")
ch.plot(tm, ii * 100, color=ORANGE, sw=1.2, dash="4,3", label="i(t) × 100 (shape only)")
ch.plot(tm, pp, color=INK, sw=2.4, label="p(t) = v · i")
ch.plot([0, 20], [P, P], color=GREEN, sw=2, label="average = P = 1,525.6 W")
ch.plot([0, 20], [0, 0], color=INK, sw=1)
ch.label(0, 4367, "max 4,367 W", dx=6, dy=-4, size=11)
ch.label(13.2, -1315, "min −1,315 W: energy flows back", dx=6, dy=14, size=11, color=RED)
ch.legend(x=ch.X(11.2), y=ch.Y(4850))
ch.save(HERE / "04_instantaneous_power.svg")

# ---- Figure 4.2: the power triangle, before and after correction to pf 0.95 ------------------------------------
c = Canvas(700, 340, "Figure 4.2: the power triangle of the RL circuit, before and after correction to power factor 0.95")
ox, oy, s = 80, 300, 0.1
c.line(ox - 10, oy, ox + 230, oy, stroke="#bbbbbb", sw=1)
c.line(ox, oy + 10, ox, oy - 270, stroke="#bbbbbb", sw=1)
c.line(ox, oy, ox + P * s, oy, stroke=GREEN, sw=3, arrow=True)
c.line(ox + P * s, oy, ox + P * s, oy - Q * s, stroke=RED, sw=3, arrow=True)
c.line(ox, oy, ox + P * s, oy - Q * s, stroke=INK, sw=3, arrow=True)
c.line(ox + P * s, oy - Q95 * s, ox + P * s, oy - Q * s, stroke=BLUE, sw=1.5, dash="4,3")
c.line(ox, oy, ox + P * s, oy - Q95 * s, stroke=BLUE, sw=2, dash="6,4", arrow=True)
c.text(ox + P * s / 2, oy + 18, f"P = {P:,.1f} W", size=12, anchor="middle", color=GREEN, weight="bold")
c.text(ox + P * s + 14, oy - Q * s + 18, f"Q = {Q:,.1f} var (before)", size=12, color=RED, weight="bold")
c.text(ox + P * s / 2 - 16, oy - Q * s / 2 - 8, f"|S| = {abs(S):,.1f} VA", size=12, anchor="end", weight="bold")
c.text(ox + 42, oy - 40, f"φ = {phi:.1f}°", size=11)
c.text(ox + P * s + 8, oy - Q95 * s + 4, f"after correction: Q = {Q95:,.1f} var", size=11, color=BLUE)
c.text(ox + P * s + 8, oy - (Q + Q95) / 2 * s - 4, "supplied by the capacitor:", size=11, color=BLUE)
c.text(ox + P * s + 8, oy - (Q + Q95) / 2 * s + 10, f"{Q - Q95:,.1f} var", size=11, color=BLUE)
tx = 440
lines = [("Power factor = P / |S| = cos φ", True),
         (f"before: {P:,.1f} / {abs(S):,.1f} = {P / abs(S):.3f}", False),
         (f"after:  {P:,.1f} / {np.hypot(P, Q95):,.1f} = 0.950", False),
         ("", False),
         ("The active power P is the same in both cases;", False),
         ("only the reactive power drawn from the source", False),
         ("shrinks, and with it |S| and the current.", False)]
for k, (txt, bold) in enumerate(lines):
    c.text(tx, 60 + 18 * k, txt, size=12 if bold else 11, weight="bold" if bold else "normal")
assert np.isclose(P / np.hypot(P, Q95), 0.95)
c.save(HERE / "04_power_triangle.svg")

# ---- Figure 4.3: source current against capacitance ------------------------------------------------------------
Cs = np.linspace(0, 300e-6, 61)
I_src = np.array([abs(V / (1 / (1 / Z + 1j * omega * C))) for C in Cs])
ch = Chart(680, 340, (0, 300), (0, 14), "parallel capacitance (µF)", "current from the source (A)",
           "Figure 4.3: power factor correction: source current against capacitor size", xticks=range(0, 301, 50),
           yticks=range(0, 15, 2), margin=(62, 20, 20, 48))
ch.plot(Cs * 1e6, I_src, color=BLUE, sw=2.2)
pts = [(0, abs(I), f"no capacitor: {abs(I):.2f} A (pf 0.537)", 8, -8, "start"),
       (pfc[0.95][0] * 1e6, pfc[0.95][1], f"114.0 µF: {pfc[0.95][1]:.2f} A (pf 0.95)", -8, 22, "end"),
       (pfc[1.0][0] * 1e6, pfc[1.0][1], f"144.2 µF: {pfc[1.0][1]:.2f} A (pf 1.00)", 4, 20, "start")]
for x, y, lab, dx, dy, anc in pts:
    ch.points([x], [y], color=RED, r=5)
    ch.label(x, y, lab, dx=dx, dy=dy, size=11, anchor=anc)
ch.label(296, 3.2, "too much capacitance: the source now supplies", dx=0, dy=0, size=11, anchor="end", color=MUTED)
ch.label(296, 3.2, "capacitive reactive power and the current rises again", dx=0, dy=14, size=11, anchor="end",
         color=MUTED)
assert np.isclose(I_src.min(), pfc[1.0][1], atol=0.01)
ch.save(HERE / "04_pf_correction.svg")

# ---- Figure 4.4: complex power balance ------------------------------------------------------------------------
ch = Chart(680, 340, (0, 4), (0, 2200), "", "power (W or var)",
           "Figure 4.4: complex power balance of the two-node network", xticks=[], yticks=range(0, 2201, 500),
           margin=(62, 20, 20, 48))
groups = [("active power P (W)", S_source.real, S_load.real, S_line.real, 1.0),
          ("reactive power Q (var)", S_source.imag, S_load.imag, S_line.imag, 3.0)]
for k, (name, src, load, line, x) in enumerate(groups):
    ch.bars([x - 0.35], [src], 0.5, color=INK, label="delivered by the source" if k == 0 else None)
    ch.bars([x + 0.35], [load], 0.5, color=BLUE, label="absorbed by the load" if k == 0 else None)
    ch.bars([x + 0.35], [line], 0.5, bottom=[load], color=RED, label="absorbed by the line" if k == 0 else None)
    ch.label(x - 0.35, src, f"{src:,.1f}", dx=0, dy=-6, size=11, anchor="middle")
    ch.label(x + 0.35, load / 2, f"{load:,.1f}", dx=0, dy=4, size=11, anchor="middle", color="#ffffff")
    ch.label(x + 0.35, load + line, f"+ {line:,.1f}", dx=0, dy=-6, size=11, anchor="middle", color=RED)
    ch.text(ch.X(x), ch.Y(0) + 18, name, size=12, anchor="middle", weight="bold")
ch.legend(x=ch.X(1.75), y=ch.Y(2150))
ch.save(HERE / "04_power_balance.svg")

# ---- Figure 4.5: the power-angle curve and the DC approximation ---------------------------------------------------
deg = np.linspace(0, 180, 61)
pa = Chart(420, 340, (0, 180), (0, 2000), "angle difference δ (degrees)", "active power P₁₂ (MW)",
           xticks=range(0, 181, 30), yticks=range(0, 2001, 500), margin=(62, 16, 34, 46))
pa.plot(deg, V_mag**2 * np.sin(np.radians(deg)) / X / 1e6, color=BLUE, sw=2.4, label="exact: V² sin δ / X")
d_top = np.degrees(2000e6 * X / V_mag**2)                # where the straight line leaves the axes
pa.plot([0, d_top], [0, 2000], color=ORANGE, sw=2, dash="6,4",
        label="DC approximation: V² δ / X")
pa.points([r[0] for r in table], [r[1] for r in table], color=RED, r=4, label="the lesson's table")
pa.plot([90, 90], [0, 1210], color=MUTED, sw=1, dash="3,3")
pa.label(90, 1210, "limit 1,210 MW at 90°", dx=6, dy=-8, size=11)
pa.text(pa.ml, 20, "A: power transfer over the 220 kV, 40 Ω line", size=12, weight="bold")
pa.legend(x=pa.X(70), y=pa.Y(560))
pb = Chart(340, 340, (0, 90), (0, 60), "angle difference δ (degrees)", "DC error (%)", xticks=range(0, 91, 15),
           yticks=range(0, 61, 10), margin=(52, 16, 34, 46))
dd = np.linspace(1, 90, 46)
pb.plot(dd, 100 * (np.radians(dd) / np.sin(np.radians(dd)) - 1), color=ORANGE, sw=2.2)
pb.points([r[0] for r in table], [100 * (r[3] - r[1]) / r[1] for r in table], color=RED, r=4)
for r in table:
    err = 100 * (r[3] - r[1]) / r[1]
    if r[0] in (10, 30, 60, 90):
        pb.label(r[0], err, f"{err:.1f} %", dx=-6, dy=-8, size=10, anchor="end")
pb.text(pb.ml, 20, "B: error of the DC approximation", size=12, weight="bold")
assert np.isclose(100 * (np.radians(90) / np.sin(np.radians(90)) - 1), 57.08, atol=0.01)
combine([(pa, 0, 0), (pb, 420, 0)], 760, 340,
        "Figure 4.5: the power-angle curve of a lossless line and the error of its linear (DC) approximation"
        ).save(HERE / "04_power_angle.svg")

print("EE-2.2 figures written and checked")
