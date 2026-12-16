"""Original figures for EE-2.1 (alternating current, phasors and impedance).

Every number in a figure is computed here with the lesson's own code (RMS, phasor sum, impedances, the RL
circuit and its time-domain check, the two-node AC network) and checked against the value the lesson prints.
Run from anywhere:  python 00_foundations/figures/make_figures_03.py   (a few seconds)
"""
import cmath
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from svgfig import INK, MUTED, PALETTE, Canvas, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE
f = 50.0
omega = 2 * np.pi * f

# ---- the lesson's numbers (copied from 03_ee2_1_ac_phasors_impedance.ipynb) -------------------------------
t = np.linspace(0, 1 / f, 200_001)[:-1]
v = 325.0 * np.cos(omega * t)
v_rms = np.sqrt(np.mean(v**2))
assert round(v_rms, 3) == 229.810 and round(325 / np.sqrt(2), 3) == 229.810

V1 = cmath.rect(230, np.radians(0))
V2 = cmath.rect(100, np.radians(-90))
V_sum = V1 + V2
assert round(abs(V_sum), 2) == 250.80 and round(np.angle(V_sum, deg=True), 2) == -23.50

L, C, R = 0.05, 200e-6, 10.0
Z_L, Z_C = 1j * omega * L, 1 / (1j * omega * C)
assert round(Z_L.imag, 3) == 15.708 and round(Z_C.imag, 3) == -15.915

Z = R + 1j * omega * L
V_src = 230 + 0j
I = V_src / Z
assert round(abs(Z), 3) == 18.621 and round(np.angle(Z, deg=True), 2) == 57.52
assert round(abs(I), 3) == 12.352 and round(np.angle(I, deg=True), 2) == -57.52 and round(abs(I) * np.sqrt(2), 3) == 17.468

v_t = lambda tt: np.sqrt(2) * 230 * np.cos(omega * tt)
sol = solve_ivp(lambda tt, i: [(v_t(tt) - R * i[0]) / L], [0, 0.2], [0.0],
                rtol=1e-10, atol=1e-12, max_step=1e-5, dense_output=True)
t_end = np.linspace(0.18, 0.2, 4001)
i_end = sol.sol(t_end)[0]
a, b = np.linalg.lstsq(np.column_stack([np.cos(omega * t_end), np.sin(omega * t_end)]), i_end, rcond=None)[0]
peak, phase = np.hypot(a, b), np.degrees(np.arctan2(-b, a))
assert np.isclose(peak, abs(I) * np.sqrt(2), rtol=1e-6) and np.isclose(phase, np.angle(I, deg=True), atol=1e-4)
lag_ms = -np.angle(I) / omega * 1000
assert round(lag_ms, 2) == 3.20

V_R, V_L = R * I, 1j * omega * L * I
assert np.isclose(V_R + V_L, V_src)
assert round(abs(V_R), 1) == 123.5 and round(abs(V_L), 1) == 194.0


def solve_fixed_ac(branches, n_nodes, injections, fixed_V):
    Y = np.zeros((n_nodes, n_nodes), dtype=complex)
    for a_, b_, z in branches:
        y = 1 / z
        Y[a_, a_] += y; Y[b_, b_] += y; Y[a_, b_] -= y; Y[b_, a_] -= y
    K = sorted(fixed_V)
    U = [i for i in range(n_nodes) if i not in fixed_V]
    V = np.zeros(n_nodes, dtype=complex)
    V[K] = [fixed_V[k] for k in K]
    I_inj = np.asarray(injections, dtype=complex)
    V[U] = np.linalg.solve(Y[np.ix_(U, U)], I_inj[U] - Y[np.ix_(U, K)] @ V[K])
    return V, Y @ V


Z_line, Z_load = 0.5 + 2j, 20 + 10j
Vn, _ = solve_fixed_ac([(1, 2, Z_line), (2, 0, Z_load)], 3, [0, 0, 0], {0: 0, 1: 230})
I_line = (Vn[1] - Vn[2]) / Z_line
assert round(abs(Vn[2]), 2) == 216.51 and round(np.angle(Vn[2], deg=True), 2) == -3.78
assert round(abs(I_line), 2) == 9.68 and round(abs(I_line) * abs(Z_line), 2) == 19.96 and round(230 - abs(Vn[2]), 2) == 13.49


def combine(parts, width, height, title):
    c = Canvas(width, height, title)
    for part, dx, dy in parts:
        c.items.append(f'<g transform="translate({dx},{dy})">')
        c.items.extend(part.items)
        c.items.append("</g>")
    return c


def phasor_axes(c, cx, cy, scale, rmax, label_re="real (V)", label_im="imaginary (V)"):
    c.line(cx - rmax * scale, cy, cx + rmax * scale, cy, stroke="#bbbbbb", sw=1)
    c.line(cx, cy + rmax * scale, cx, cy - rmax * scale, stroke="#bbbbbb", sw=1)
    c.text(cx + rmax * scale, cy + 16, label_re, size=11, anchor="end", color=MUTED)
    c.text(cx + 6, cy - rmax * scale + 4, label_im, size=11, color=MUTED)


def arrow(c, cx, cy, scale, z_from, z_to, color, sw=2.6, dash=None):
    c.line(cx + z_from.real * scale, cy - z_from.imag * scale, cx + z_to.real * scale, cy - z_to.imag * scale,
           stroke=color, sw=sw, dash=dash, arrow=True)


# ---- Figure 3.1: RMS ----------------------------------------------------------------------------------------------
tt = np.linspace(0, 20, 81)
ch = Chart(680, 340, (0, 20), (-350, 350), "time (ms)", "voltage (V)",
           "Figure 3.1: one period of a 325 V peak sinusoid and its RMS value", xticks=range(0, 21, 5),
           yticks=range(-300, 301, 100), margin=(62, 20, 20, 48))
ch.plot(tt, 325 * np.cos(omega * tt / 1000), color=BLUE, sw=2.2, label="v(t) = 325 V · cos(ωt)")
ch.plot([0, 20], [v_rms, v_rms], color=RED, sw=1.8, dash="6,4", label="RMS = 325 / √2 = 229.8 V")
ch.plot([0, 20], [-v_rms, -v_rms], color=RED, sw=1.0, dash="2,4")
ch.plot([0, 20], [0, 0], color=INK, sw=1)
ch.label(0, 325, "peak +325 V", dx=8, dy=-4, size=11)
ch.label(10, -325, "peak −325 V", dx=10, dy=4, size=11)
ch.label(20, 0, "one period = 1 / 50 Hz = 20 ms", dx=-6, dy=-8, size=11, anchor="end", color=MUTED)
ch.legend(x=ch.X(11.5), y=ch.Y(330))
ch.save(HERE / "03_rms.svg")

# ---- Figure 3.2: adding phasors = adding waves --------------------------------------------------------------------
pa = Canvas(320, 340, "")
cx, cy, s = 50, 120, 1.0
pa.line(cx - 10, cy, cx + 255, cy, stroke="#bbbbbb", sw=1)
pa.line(cx, cy - 60, cx, cy + 115, stroke="#bbbbbb", sw=1)
pa.text(cx + 255, cy + 16, "real", size=10, anchor="end", color=MUTED)
pa.text(cx + 6, cy - 50, "imaginary", size=10, color=MUTED)
arrow(pa, cx, cy, s, 0, V1, BLUE)
arrow(pa, cx, cy, s, V1, V1 + V2, GREEN, dash="5,3")
arrow(pa, cx, cy, s, 0, V2, GREEN)
arrow(pa, cx, cy, s, 0, V_sum, RED)
pa.text(cx + 115, cy - 8, "V₁ = 230 V ∠ 0°", size=11, anchor="middle", color=BLUE)
pa.text(cx + 8, cy + 116, "V₂ = 100 V ∠ −90°", size=11, color=GREEN)
pa.text(cx + 150, cy + 132, "V₁ + V₂ = 250.8 V ∠ −23.5°", size=11, anchor="middle", color=RED, weight="bold")
pa.text(cx + 236, cy + 50, "V₂", size=11, color=GREEN)
pa.text(160, 22, "A: phasor diagram", size=12, anchor="middle", weight="bold")
pa.text(160, 300, "|V₁| + |V₂| = 330 V, but |V₁ + V₂| = 250.8 V", size=11, anchor="middle", color=MUTED)
pb = Chart(440, 340, (0, 20), (-400, 400), "time (ms)", "voltage (V)", xticks=range(0, 21, 5),
           yticks=range(-400, 401, 200), margin=(64, 16, 34, 46))
tms = np.linspace(0, 20, 61)
w = lambda P: np.sqrt(2) * abs(P) * np.cos(omega * tms / 1000 + np.angle(P))
pb.plot(tms, w(V1), color=BLUE, sw=1.8, label="v₁(t)")
pb.plot(tms, w(V2), color=GREEN, sw=1.8, label="v₂(t)")
pb.plot(tms, w(V1) + w(V2), color=RED, sw=2.4, label="v₁(t) + v₂(t), peak √2 · 250.8 = 354.7 V")
assert round(np.sqrt(2) * abs(V_sum), 1) == 354.7
pb.text(pb.ml, 20, "B: the same sum in time", size=12, weight="bold")
pb.legend(x=pb.X(5.5), y=pb.Y(-245))
combine([(pa, 0, 0), (pb, 320, 0)], 760, 340, "Figure 3.2: adding two sinusoids is adding their phasors").save(
    HERE / "03_phasor_sum.svg")

# ---- Figure 3.3: impedances in the complex plane, and reactance against frequency ----------------------------------
pa = Canvas(330, 330, "")
cx, cy, s = 180, 165, 7.0
phasor_axes(pa, cx, cy, s, 19, "resistance R (Ω)", "reactance X (Ω)")
arrow(pa, cx, cy, s, 0, 10 + 0j, INK)
arrow(pa, cx, cy, s, 0, Z_L, BLUE)
arrow(pa, cx, cy, s, 0, Z_C, RED)
pa.text(cx + 35, cy - 8, "10 Ω, 0°", size=11, anchor="middle")
pa.text(cx - 6, cy + 4, "resistor:", size=11, anchor="end")
pa.text(cx - 6, cy - Z_L.imag * s + 4, "inductor j15.708 Ω, +90°", size=11, anchor="end", color=BLUE)
pa.text(cx - 6, cy - Z_C.imag * s + 4, "capacitor −j15.915 Ω, −90°", size=11, anchor="end", color=RED)
arrow(pa, cx, cy, s, 0, Z, PURPLE, sw=1.8, dash="5,3")
pa.text(cx + Z.real * s + 6, cy - Z.imag * s + 4, "R + jωL", size=11, color=PURPLE)
pa.text(165, 22, "A: impedance at 50 Hz", size=12, anchor="middle", weight="bold")
fr = np.array([5.0, 100.0])
pb = Chart(440, 330, (0, 100), (0, 60), "frequency (Hz)", "|reactance| (Ω)", xticks=range(0, 101, 20),
           yticks=range(0, 61, 10), margin=(56, 16, 34, 46))
pb.plot(fr, 2 * np.pi * fr * L, color=BLUE, sw=2.2, label="inductor 50 mH: ωL grows with f")
fr2 = np.geomspace(13.3, 100, 40)
pb.plot(fr2, 1 / (2 * np.pi * fr2 * C), color=RED, sw=2.2, label="capacitor 200 µF: 1/(ωC) falls with f")
pb.plot([50, 50], [0, 60], color=MUTED, sw=1, dash="3,3")
pb.points([50, 50], [Z_L.imag, -Z_C.imag], color=INK, r=4)
pb.label(50, 22, "50 Hz", dx=6, dy=0, size=11, color=MUTED)
pb.text(pb.ml, 20, "B: reactance depends on frequency", size=12, weight="bold")
pb.legend(x=pb.X(36), y=pb.Y(57))
combine([(pa, 0, 0), (pb, 330, 0)], 770, 330, "Figure 3.3: impedances of the lesson's three elements").save(
    HERE / "03_impedance.svg")

# ---- Figure 3.4: the RL circuit in time -----------------------------------------------------------------------------
pa = Chart(380, 330, (0, 60), (-350, 350), "time (ms)", "voltage (V) / current × 10 (A)", xticks=range(0, 61, 20),
           yticks=range(-300, 301, 150), margin=(60, 16, 34, 46))
ts = np.linspace(0, 0.06, 121)
pa.plot(ts * 1000, v_t(ts), color=BLUE, sw=1.6)
pa.plot(ts * 1000, sol.sol(ts)[0] * 10, color=RED, sw=2.2)
pa.text(pa.ml, 20, "A: start-up, solved numerically", size=12, weight="bold")
pb = Chart(380, 330, (180, 200), (-350, 350), "time (ms)", "", xticks=range(180, 201, 5),
           yticks=range(-300, 301, 150), margin=(40, 16, 34, 46))
te = np.linspace(0.18, 0.2, 61)
pb.plot(te * 1000, v_t(te), color=BLUE, sw=1.6, label="source voltage v(t), peak 325.3 V")
pb.plot(te * 1000, sol.sol(te)[0] * 10, color=RED, sw=2.2, label="current i(t) × 10, peak 17.47 A")
pb.plot([180, 200], [0, 0], color=INK, sw=1)
t_peak = 180 + lag_ms
pb.line(pb.X(180), pb.Y(335), pb.X(t_peak), pb.Y(335), stroke=INK, sw=1.2, arrow=True)
pb.text(pb.X(t_peak) + 4, pb.Y(335) + 4, f"current peaks {lag_ms:.2f} ms later (57.5°)", size=10)
pb.text(pb.ml, 20, "B: steady state (last cycle)", size=12, weight="bold")
pb.legend(x=pb.X(181), y=pb.Y(-255))
assert round(np.sqrt(2) * 230, 1) == 325.3
combine([(pa, 0, 0), (pb, 380, 0)], 760, 330,
        "Figure 3.4: the RL circuit solved in time: start-up transient and the steady-state lag").save(HERE / "03_rl_time.svg")

# ---- Figure 3.5: KVL as a phasor triangle -----------------------------------------------------------------------
c = Canvas(680, 330, "Figure 3.5: KVL with phasors in the RL circuit")
cx, cy, s = 80, 170, 1.15
c.line(cx - 10, cy, cx + 260 * s, cy, stroke="#bbbbbb", sw=1)
c.line(cx, cy - 60, cx, cy + 140, stroke="#bbbbbb", sw=1)
c.text(cx + 260 * s, cy + 16, "real (V)", size=10, anchor="end", color=MUTED)
c.text(cx + 6, cy - 50, "imaginary (V)", size=10, color=MUTED)
arrow(c, cx, cy, s, 0, V_R, ORANGE)
arrow(c, cx, cy, s, V_R, V_R + V_L, BLUE)
arrow(c, cx, cy, s, 0, V_src, INK, sw=3)
mR = V_R / 2
c.text(cx + V_R.real * s, cy - V_R.imag * s + 20, f"V_R = {abs(V_R):.1f} V ∠ {np.angle(V_R, deg=True):.1f}° (in phase with I)",
       size=11, anchor="middle", color=ORANGE)
mL = V_R + V_L / 2
c.text(cx + mL.real * s + 10, cy - mL.imag * s, f"V_L = {abs(V_L):.1f} V ∠ {np.angle(V_L, deg=True):.1f}°",
       size=11, color=BLUE)
c.text(cx + 115 * s, cy - 10, "V_source = 230 V ∠ 0°", size=11, anchor="middle", weight="bold")
c.text(400, 60, "The arrows close: V_R + V_L = V_source.", size=12, weight="bold")
c.text(400, 80, f"Magnitudes: {abs(V_R):.1f} + {abs(V_L):.1f} = {abs(V_R) + abs(V_L):.1f} V ≠ 230 V,", size=11)
c.text(400, 96, "because V_R and V_L are 90° apart:", size=11)
c.text(400, 112, f"√({abs(V_R):.1f}² + {abs(V_L):.1f}²) = {np.hypot(abs(V_R), abs(V_L)):.1f} V", size=11)
assert np.isclose(np.hypot(abs(V_R), abs(V_L)), 230)
assert np.isclose(np.angle(V_L, deg=True) - np.angle(V_R, deg=True), 90)
c.save(HERE / "03_kvl_phasors.svg")

# ---- Figure 3.6: the two-node AC network and its phasors ----------------------------------------------------------
c = Canvas(760, 330, "Figure 3.6: a 230 V source feeding a load through a line, and the phasor diagram of its voltages")
c.text(170, 22, "A: the network", size=12, anchor="middle", weight="bold")
for x1, y1, x2, y2 in [(60, 100, 130, 100), (210, 100, 280, 100), (280, 100, 280, 150), (280, 230, 280, 290),
                       (60, 290, 280, 290), (60, 100, 60, 173), (60, 217, 60, 290)]:
    c.line(x1, y1, x2, y2, stroke="#444441", sw=1.5)
c.circle(60, 195, 22, fill="#E6F1FB", stroke="#185FA5")
c.text(60, 201, "~", size=18, anchor="middle", color="#185FA5", weight="bold")
c.rect(130, 90, 80, 20, fill="#FAEEDA", stroke="#854F0B", rx=3)
c.rect(270, 150, 20, 80, fill="#FAEEDA", stroke="#854F0B", rx=3)
c.circle(60, 100, 4, fill="#444441")
c.circle(280, 100, 4, fill="#444441")
c.text(50, 58, "node 1: 230 V ∠ 0°", size=11, weight="bold")
c.text(310, 80, "node 2: 216.51 V ∠ −3.78°", size=11, anchor="end", weight="bold")
c.text(170, 128, "line 0.5 + j2 Ω", size=11, anchor="middle", color=MUTED)
c.text(298, 186, "load", size=11, color=MUTED)
c.text(298, 202, "20 + j10 Ω", size=11, color=MUTED)
c.text(170, 312, f"line current {abs(I_line):.2f} A", size=11, anchor="middle", color=RED)
c.text(560, 22, "B: voltage phasors near their tips", size=12, anchor="middle", weight="bold")
X0, Y0, s, r0 = 390, 130, 3.0, 140.0                      # the real axis is shown from 140 V to 240 V
P = lambda z: (X0 + (z.real - r0) * s, Y0 - z.imag * s)
c.line(X0, Y0, X0 + 100 * s, Y0, stroke="#bbbbbb", sw=1)
for re_ in (140, 160, 180, 200, 220, 240):
    c.line(X0 + (re_ - r0) * s, Y0 - 3, X0 + (re_ - r0) * s, Y0 + 3, stroke="#bbbbbb", sw=1)
    c.text(X0 + (re_ - r0) * s, Y0 + 14, f"{re_}", size=10, anchor="middle", color=MUTED)
c.text(X0, Y0 - 10, "real part (V)", size=10, color=MUTED)
for z, col in [(Vn[1], INK), (Vn[2], BLUE)]:
    start = z * r0 / z.real                              # where the phasor (drawn from 0) crosses real = 140 V
    (xs, ys), (xe, ye) = P(start), P(z)
    c.line(xs, ys, xe, ye, stroke=col, sw=2.6, arrow=True)
c.text(560, Y0 - 10, "V₁ = 230 V ∠ 0°", size=11, anchor="middle")
(x2, y2) = P(Vn[2])
c.text(x2 - 120, y2 + 6, "V₂ = 216.51 V ∠ −3.78°", size=11, anchor="end", color=BLUE)
(x1, y1) = P(Vn[1])
c.line(x2, y2, x1, y1, stroke=RED, sw=2.6, arrow=True)
c.text(x1 + 8, y2 - 18, "line drop", size=11, color=RED)
c.text(x1 + 8, y2 - 4, "I · Z_line", size=11, color=RED)
c.text(x1 + 8, y2 + 10, "= 19.96 V", size=11, color=RED)
r2 = abs(Vn[2])
c.polyline([P(cmath.rect(r2, np.radians(d))) for d in np.linspace(np.angle(Vn[2], deg=True), 0, 20)],
           stroke=MUTED, sw=1, dash="3,3")
(xr, _) = P(complex(r2, 0))
yb = Y0 + 110
c.line(xr, Y0, xr, yb + 6, stroke=PURPLE, sw=1, dash="2,3")
c.line(x1, Y0, x1, yb + 6, stroke=PURPLE, sw=1, dash="2,3")
c.line(xr, yb, x1, yb, stroke=PURPLE, sw=1.8)
c.text(x1, yb + 22, "|V₁| − |V₂| = 13.49 V", size=11, anchor="end", color=PURPLE)
c.text(560, 300, "Only part of the 19.96 V drop shortens the voltage;", size=11, anchor="middle", color=MUTED)
c.text(560, 316, "the rest turns it by −3.78°. Both axes use the same scale.", size=11, anchor="middle", color=MUTED)
c.save(HERE / "03_two_node_ac.svg")

print("EE-2.1 figures written and checked")
