"""Original figures for EE-2.3 (the AC power flow: two buses, Newton's method, voltage limits).

Every number in a figure is computed here with the lesson's own code (Newton power flow, power balance, P-V curves,
PV bus) and checked against the value the lesson prints. pandapower is not needed: its results equal the lesson's
own Newton solver to six decimals, which the lesson checks.
Run from anywhere:  python 00_foundations/figures/make_figures_05.py   (a few seconds)
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from svgfig import INK, MUTED, PALETTE, Canvas, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE

# ---- the lesson's code (copied from 05_ee2_3_ac_power_flow.ipynb) -------------------------------------------------
V_slack = 220.0 + 0j
Z_line = (0.05 + 0.4j) * 100
y = 1 / Z_line
Y = np.array([[y, -y], [-y, y]])
S_load = 150 + 50j


def voltages(x):
    return np.array([V_slack, x[1] * np.exp(1j * x[0])])


def mismatch(x):
    V = voltages(x)
    d = V[1] * np.conj(Y[1] @ V) - (-S_load)
    return np.array([d.real, d.imag])


def numerical_jacobian(F, x, h=1e-6):
    return np.column_stack([(F(x + e) - F(x - e)) / (2 * h) for e in np.eye(len(x)) * h])


x = np.array([0.0, 220.0])
hist = []
for k in range(10):
    F = mismatch(x)
    hist.append(np.abs(F).max())
    if np.abs(F).max() < 1e-9:
        break
    x = x + np.linalg.solve(numerical_jacobian(mismatch, x), -F)
assert len(hist) == 5 and [f"{m:.1e}" for m in hist[:4]] == ["1.5e+02", "1.1e+01", "1.9e-01", "6.0e-05"]
assert hist[4] < 1e-9
assert round(x[1], 6) == 204.770969 and round(np.degrees(x[0]), 6) == -7.333068

V = voltages(x)
S_inj = V * np.conj(Y @ V)
I_line = (V[0] - V[1]) / Z_line
losses = abs(I_line) ** 2 * Z_line
assert np.isclose(S_inj.sum(), losses)
assert [round(v, 3) for v in (S_inj[0].real, S_inj[0].imag, losses.real, losses.imag)] == [152.981, 73.849, 2.981, 23.849]


def solve_load(P, Q, x0, tol=1e-8, max_iter=40):
    def F(x_):
        V_ = voltages(x_)
        d = V_[1] * np.conj(Y[1] @ V_) + (P + 1j * Q)
        return np.array([d.real, d.imag])
    x_ = np.array(x0, dtype=float)
    for k in range(max_iter):
        if np.abs(F(x_)).max() < tol:
            return x_, np.linalg.det(numerical_jacobian(F, x_)), k
        x_ = x_ + np.linalg.solve(numerical_jacobian(F, x_), -F(x_))
    return None, None, max_iter


def pv_curve(q_per_p, step=10.0):
    points, x0, P = [], [0.0, 220.0], step
    while True:
        sol, det, iters = solve_load(P, q_per_p * P, x0)
        if sol is None:
            return points, P
        points.append((P, sol[1], det))
        x0, P = sol, P + step


c95, fail95 = pv_curve(1 / 3)
c1, fail1 = pv_curve(0.0)
assert (c95[-1][0], fail95, c1[-1][0], fail1) == (390, 400, 530, 540)
assert round(c95[19][1], 2) == 198.05 and round(c95[-1][1], 2) == 145.12 and round(c95[-1][2], 2) == 716.16
lossless_limit = 220.0**2 / (2 * 40.0)
assert round(lossless_limit) == 605
P_at_09 = max(p for p, v, _ in c95 if v >= 198.0)            # largest solved load still above 0.9 pu
assert P_at_09 == 200


def mismatch_pv(theta):
    V_ = voltages([theta[0], 220.0])
    return np.array([(V_[1] * np.conj(Y[1] @ V_)).real + S_load.real])


theta = np.array([0.0])
for _ in range(10):
    if abs(mismatch_pv(theta)[0]) < 1e-9:
        break
    theta = theta + np.linalg.solve(numerical_jacobian(mismatch_pv, theta), -mismatch_pv(theta))
V_pv = voltages([theta[0], 220.0])
S_pv = V_pv * np.conj(Y @ V_pv)
Q_gen = S_pv[1].imag + S_load.imag
assert round(Q_gen, 2) == 78.53 and round(np.degrees(theta[0]), 3) == -7.291 and round(S_pv[0].imag, 2) == -9.27
I_pv = (V_pv[0] - V_pv[1]) / Z_line
loss_pv = abs(I_pv) ** 2 * Z_line
assert np.isclose(S_pv[0].imag + Q_gen, S_load.imag + loss_pv.imag)


def combine(parts, width, height, title):
    c = Canvas(width, height, title)
    for part, dx, dy in parts:
        c.items.append(f'<g transform="translate({dx},{dy})">')
        c.items.extend(part.items)
        c.items.append("</g>")
    return c


# ---- Figure 5.1: the two-bus network and its bus types ----------------------------------------------------------
c = Canvas(760, 300, "Figure 5.1: the lesson's two-bus network, with what is specified and what the power flow solves")
c.text(380, 22, "slack bus 1 feeds load bus 2 (a PQ bus) over a 100 km, 220 kV line", size=12, anchor="middle",
       weight="bold")
x0, y0 = 150, 150
c.line(x0, y0 - 40, x0, y0 + 40, stroke=INK, sw=5)
c.line(x0 + 360, y0 - 40, x0 + 360, y0 + 40, stroke=INK, sw=5)
c.line(x0, y0, x0 + 140, y0, stroke="#444441", sw=1.5)
c.rect(x0 + 140, y0 - 10, 80, 20, fill="#FAEEDA", stroke="#854F0B", rx=3)
c.line(x0 + 220, y0, x0 + 360, y0, stroke="#444441", sw=1.5)
c.text(x0 + 180, y0 - 18, "Z = 5 + j40 Ω", size=11, anchor="middle", color=MUTED)
c.circle(x0 - 50, y0, 20, fill="#E6F1FB", stroke="#185FA5")
c.text(x0 - 50, y0 + 6, "~", size=16, anchor="middle", color="#185FA5", weight="bold")
c.line(x0 - 30, y0, x0, y0, stroke="#444441", sw=1.5)
c.line(x0 + 360, y0, x0 + 420, y0, stroke="#444441", sw=1.5)
c.line(x0 + 420, y0, x0 + 420, y0 + 40, stroke=RED, sw=2.6, arrow=True)
c.text(x0 + 434, y0 + 34, "load 150 MW + j50 Mvar", size=11, color=RED)
c.text(x0, y0 - 60, "bus 1: slack", size=12, anchor="middle", weight="bold")
c.text(x0 + 360, y0 - 60, "bus 2: PQ (load)", size=12, anchor="middle", weight="bold")
c.text(x0 - 100, y0 + 68, "specified: |V₁| = 220 kV, θ₁ = 0", size=11, color=BLUE)
c.text(x0 - 100, y0 + 84, f"solved: P₁ = {S_inj[0].real:.1f} MW, Q₁ = {S_inj[0].imag:.1f} Mvar", size=11, color=GREEN)
c.text(x0 + 270, y0 + 68, "specified: P₂ = −150 MW, Q₂ = −50 Mvar", size=11, color=BLUE)
c.text(x0 + 270, y0 + 84, f"solved: |V₂| = {x[1]:.2f} kV, θ₂ = {np.degrees(x[0]):.2f}°".replace("-", "−"), size=11, color=GREEN)
c.text(380, 280, f"line losses {losses.real:.2f} MW + j{losses.imag:.2f} Mvar: the slack covers them", size=11,
       anchor="middle", color=MUTED)
c.save(HERE / "05_two_bus.svg")

# ---- Figure 5.2: Newton's quadratic convergence -----------------------------------------------------------------
logm = np.log10(hist)
ch = Chart(640, 320, (-0.3, 4.3), (-13, 3), "iteration", "largest mismatch (MVA, log scale)",
           "Figure 5.2: Newton's method on the two-bus power flow", xticks=range(0, 5), yticks=[],
           margin=(70, 20, 20, 48))
for e in range(-12, 3, 3):
    ch.line(ch.ml, ch.Y(e), ch.w - ch.mr, ch.Y(e), stroke="#e3e3e3", sw=1)
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    ch.text(ch.ml - 6, ch.Y(e) + 4, f"10{sup}", size=11, anchor="end", color=MUTED)
ch.plot(range(5), logm, color=BLUE, sw=2.2)
ch.points(range(5), logm, color=RED, r=5)
labs = ["150 MVA (flat start)", "11 MVA", "0.19 MVA", "6.0 × 10⁻⁵ MVA", "6.3 × 10⁻¹² MVA"]
for k, s in enumerate(labs):
    ch.label(k, logm[k], s, dx=-10 if k == 4 else 10, dy=-6, size=11, anchor="end" if k == 4 else "start")
ch.plot([-0.3, 4.3], [-9, -9], color=MUTED, sw=1, dash="4,3")
ch.label(4.3, -9, "stopping tolerance 10⁻⁹ MVA", dx=-4, dy=-6, size=10, anchor="end", color=MUTED)
ch.save(HERE / "05_newton.svg")

# ---- Figure 5.3: P-V curves and the Jacobian determinant ---------------------------------------------------------
pa = Chart(440, 340, (0, 620), (100, 230), "load P at bus 2 (MW)", "voltage at bus 2 (kV)", xticks=range(0, 601, 100),
           yticks=range(100, 231, 20), margin=(60, 16, 34, 46))
pa.plot([p for p, *_ in c95], [v for _, v, _ in c95], color=BLUE, sw=2.2, label="power factor 0.949 lagging")
pa.plot([p for p, *_ in c1], [v for _, v, _ in c1], color=GREEN, sw=2.2, label="unity power factor")
pa.plot([0, 620], [198, 198], color=RED, sw=1.2, dash="5,3", label="0.90 per unit = 198 kV")
pa.plot([lossless_limit, lossless_limit], [100, 230], color=MUTED, sw=1, dash="3,3")
pa.label(lossless_limit, 110, "605 MW: V²/(2X), no resistance", dx=-4, dy=0, size=10, anchor="end", color=MUTED)
pa.points([390, 530], [c95[-1][1], c1[-1][1]], color=INK, r=4)
pa.label(390, c95[-1][1], "last solution 390 MW", dx=-6, dy=16, size=10, anchor="end")
pa.label(530, c1[-1][1], "530 MW", dx=-6, dy=16, size=10, anchor="end")
pa.points([P_at_09], [c95[19][1]], color=RED, r=4)
pa.label(P_at_09, c95[19][1], "200 MW at 198 kV", dx=6, dy=16, size=10, color=RED)
pa.text(pa.ml, 20, "A: the P–V curves (nose curves)", size=12, weight="bold")
pa.legend(x=pa.X(20), y=pa.Y(126))
pb = Chart(320, 340, (0, 620), (0, 7000), "load P at bus 2 (MW)", "Jacobian determinant", xticks=range(0, 601, 200),
           yticks=range(0, 7001, 1000), margin=(56, 16, 34, 46))
pb.plot([p for p, *_ in c95], [d for *_, d in c95], color=BLUE, sw=2.2)
pb.plot([p for p, *_ in c1], [d for *_, d in c1], color=GREEN, sw=2.2)
pb.text(pb.ml, 20, "B: the warning sign", size=12, weight="bold")
pb.label(390, c95[-1][2], "716 at 390 MW", dx=4, dy=-8, size=10)
combine([(pa, 0, 0), (pb, 440, 0)], 760, 340,
        "Figure 5.3: how far the load can grow: P–V curves and the Jacobian determinant").save(HERE / "05_pv_curve.svg")

# ---- Figure 5.4: PQ bus against PV bus ---------------------------------------------------------------------------
c = Canvas(760, 330, "Figure 5.4: the same load without and with a voltage-controlling generator at bus 2")
for k, (title, v2, th, q_slack, q_gen, loss_q) in enumerate([
        ("A: bus 2 is a PQ bus (no generator)", x[1], np.degrees(x[0]), S_inj[0].imag, None, losses.imag),
        ("B: bus 2 is a PV bus (generator holds 220 kV)", 220.0, np.degrees(theta[0]), S_pv[0].imag, Q_gen, loss_pv.imag)]):
    ox = 10 + 370 * k
    c.text(ox + 170, 24, title, size=12, anchor="middle", weight="bold")
    c.line(ox + 40, 70, ox + 40, 150, stroke=INK, sw=5)
    c.line(ox + 240, 70, ox + 240, 150, stroke=INK, sw=5)
    c.line(ox + 40, 110, ox + 100, 110, stroke="#444441", sw=1.5)
    c.rect(ox + 100, 100, 80, 20, fill="#FAEEDA", stroke="#854F0B", rx=3)
    c.line(ox + 180, 110, ox + 240, 110, stroke="#444441", sw=1.5)
    c.text(ox + 40, 62, "bus 1 (slack)", size=11, anchor="middle")
    c.text(ox + 240, 62, f"bus 2: {v2:.2f} kV, {th:.2f}°".replace("-", "−"), size=11, anchor="middle", color=BLUE,
           weight="bold")
    direction = 1 if q_slack > 0 else -1
    c.line(ox + 80 - 25 * direction, 180, ox + 80 + 25 * direction, 180, stroke=PURPLE, sw=2.6, arrow=True)
    c.text(ox + 80, 202, f"slack: {q_slack:+.2f} Mvar".replace("-", "−"), size=11, anchor="middle", color=PURPLE)
    c.text(ox + 80, 216, "(+ supplies, − absorbs)", size=10, anchor="middle", color=MUTED)
    c.text(ox + 140, 142, f"line uses {loss_q:.2f} Mvar", size=10, anchor="middle", color=MUTED)
    c.line(ox + 240, 160, ox + 240, 195, stroke=RED, sw=2.4, arrow=True)
    c.text(ox + 250, 192, "load 50 Mvar", size=11, color=RED)
    if q_gen is not None:
        c.line(ox + 300, 85, ox + 250, 85, stroke=GREEN, sw=2.6, arrow=True)
        c.text(ox + 306, 82, "generator", size=11, color=GREEN, weight="bold")
        c.text(ox + 306, 97, f"{q_gen:.2f} Mvar", size=11, color=GREEN, weight="bold")
    c.text(ox + 170, 250, (f"reactive balance: {q_slack:.2f}" + (f" + {q_gen:.2f}" if q_gen else "") +
           f" = 50 + {loss_q:.2f} Mvar").replace("-", "−"), size=11, anchor="middle")
c.line(380, 40, 380, 280, stroke="#dddddd", sw=1)
c.text(380, 300, "Holding the voltage costs reactive power, not active power: θ₂ barely moves (−7.33° → −7.29°).",
       size=11, anchor="middle", color=MUTED)
assert np.isclose(S_inj[0].imag, 50 + losses.imag)
c.save(HERE / "05_pv_bus.svg")

print("EE-2.3 figures written and checked")
