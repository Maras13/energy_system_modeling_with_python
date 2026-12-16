"""Original figures for EE-1.2 (sources, superposition and Thevenin equivalents).

Every number in a figure is computed here with the lesson's own code (solve_fixed, superposition, Thevenin,
maximum power) and checked against the value the lesson prints. Run from anywhere:
python 00_foundations/figures/make_figures_02.py   (under a second)
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from svgfig import INK, MUTED, PALETTE, Canvas, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE

# ---- the lesson's code (copied from 02_ee1_2_sources_superposition_thevenin.ipynb) -------------------------
E, R_int = 100.0, 0.5
table = [(I, E - I * R_int) for I in (0, 5, 10, 20)]
assert [v for _, v in table] == [100.0, 97.5, 95.0, 90.0]
assert np.isclose(20**2 * R_int, 200.0) and np.isclose(90.0 * 20, 1800.0)

BRANCHES = [(1, 2, 2.0), (2, 3, 3.0), (2, 0, 10.0), (3, 0, 20.0)]


def full_conductance(branches, n_nodes):
    G = np.zeros((n_nodes, n_nodes))
    for a, b, r in branches:
        g = 1.0 / r
        G[a, a] += g; G[b, b] += g; G[a, b] -= g; G[b, a] -= g
    return G


def solve_fixed(branches, n_nodes, injections_A, fixed_V):
    G = full_conductance(branches, n_nodes)
    K = sorted(fixed_V)
    U = [i for i in range(n_nodes) if i not in fixed_V]
    V = np.zeros(n_nodes)
    V[K] = [fixed_V[k] for k in K]
    I = np.asarray(injections_A, dtype=float)
    V[U] = np.linalg.solve(G[np.ix_(U, U)], I[U] - G[np.ix_(U, K)] @ V[K])
    return V, G @ V


pv = np.array([0, 0, 0, 2.0])
V, inj = solve_fixed(BRANCHES, 4, pv, {0: 0.0, 1: 100.0})
assert np.allclose(V.round(3), [0, 100, 80.405, 75.135]) and np.allclose(inj.round(3), [-11.797, 9.797, 0, 2])
cur = {(a, b): (V[a] - V[b]) / r for a, b, r in BRANCHES}
assert np.isclose(cur[(2, 3)] + 2.0, cur[(3, 0)]) and np.isclose(cur[(1, 2)], cur[(2, 3)] + cur[(2, 0)])   # KCL
p_source, p_pv = V[1] * inj[1], V[3] * pv[3]
heat = sum((V[a] - V[b]) ** 2 / r for a, b, r in BRANCHES)
assert [round(x, 1) for x in (p_source, p_pv, heat)] == [979.7, 150.3, 1130.0]

V_A, _ = solve_fixed(BRANCHES, 4, np.zeros(4), {0: 0.0, 1: 100.0})
V_B, _ = solve_fixed(BRANCHES, 4, pv, {0: 0.0, 1: 0.0})
assert np.allclose(V_A + V_B, V)
assert np.allclose(V_A[2:].round(3), [77.703, 67.568]) and np.allclose(V_B[2:].round(3), [2.703, 7.568])


def loss(volts, a, b, r):
    return (volts[a] - volts[b]) ** 2 / r


loss_rows = [(f"{a}–{b}", loss(V_A, a, b, r) + loss(V_B, a, b, r), loss(V, a, b, r)) for a, b, r in BRANCHES]
assert [round(s, 2) for _, s, _ in loss_rows] == [252.24, 42.13, 604.50, 231.13]
assert [round(x, 2) for _, _, x in loss_rows] == [191.97, 9.26, 646.50, 282.26]

seen3 = [(1, 2, 2.0), (2, 3, 3.0), (2, 0, 10.0)]
V_open, _ = solve_fixed(seen3, 4, np.zeros(4), {0: 0.0, 1: 100.0})
V_th = V_open[3]
_, inj_short = solve_fixed(seen3, 4, np.zeros(4), {0: 0.0, 1: 100.0, 3: 0.0})
I_sc = -inj_short[3]
R_th = V_th / I_sc
assert [round(x, 3) for x in (V_th, I_sc, R_th)] == [83.333, 17.857, 4.667]
checks = []
for R_load in (5.0, 20.0, 50.0):
    V_full, _ = solve_fixed(seen3 + [(3, 0, R_load)], 4, np.zeros(4), {0: 0.0, 1: 100.0})
    checks.append((R_load, V_full[3] / R_load))
    assert np.isclose(V_full[3] / R_load, V_th / (R_th + R_load))
assert [round(c, 5) for _, c in checks] == [8.62069, 3.37838, 1.52439]
P_max = V_th**2 / (4 * R_th)
assert round(P_max, 1) == 372.0


def combine(parts, width, height, title):
    c = Canvas(width, height, title)
    for part, dx, dy in parts:
        c.items.append(f'<g transform="translate({dx},{dy})">')
        c.items.extend(part.items)
        c.items.append("</g>")
    return c


# ---- Figure 2.1: a real source sags under load ----------------------------------------------------------------
I_all = np.linspace(0, 200, 41)
a = Chart(380, 320, (0, 200), (0, 110), "current delivered (A)", "terminal voltage (V)", xticks=range(0, 201, 50),
          yticks=range(0, 111, 20), margin=(56, 16, 34, 46))
a.plot([0, 200], [E, E - 200 * R_int], color=BLUE, sw=2.2)
a.points([i for i, _ in table], [v for _, v in table], color=RED, r=4)
a.label(20, 90, "the lesson's table (0–20 A)", dx=8, dy=-10, size=11)
a.label(196, 40, "short circuit at 200 A", dx=0, dy=0, size=11, anchor="end")
a.text(a.ml, 20, "A: V = E − I · R_int", size=12, weight="bold")
b = Chart(380, 320, (0, 200), (0, 21), "current delivered (A)", "power (kW)", xticks=range(0, 201, 50),
          yticks=range(0, 21, 5), margin=(56, 16, 34, 46))
b.plot(I_all, (E - I_all * R_int) * I_all / 1000, color=GREEN, sw=2.2)
b.plot(I_all, I_all**2 * R_int / 1000, color=ORANGE, sw=2.2, dash="6,4")
b.points([100], [5.0], color=GREEN, r=4)
b.label(100, 5.0, "max 5 kW at 100 A", dx=0, dy=-10, size=11, anchor="middle")
b.label(160, 0.5 * 160**2 / 1000, "lost inside", dx=-6, dy=0, size=11, anchor="end", color=ORANGE)
b.label(40, (E - 20) * 40 / 1000, "delivered to the load", dx=8, dy=8, size=11, color=GREEN)
b.text(b.ml, 20, "B: delivered V · I and lost I² · R_int", size=12, weight="bold")
assert np.isclose(((E - I_all * R_int) * I_all).max(), 5000.0)
combine([(a, 0, 0), (b, 380, 0)], 760, 320,
        "Figure 2.1: a 100 V source with 0.5 ohm internal resistance under increasing load").save(HERE / "02_source_sag.svg")

# ---- Figure 2.2 is the existing drawing images/ee1_2_three_node_network.svg ---------------------------------

# ---- Figure 2.3: the solved network ---------------------------------------------------------------------------
c = Canvas(720, 390, "Figure 2.3: the solved three-node network: node voltages, branch currents and injections")
for x1, y1, x2, y2 in [(90, 80, 190, 80), (270, 80, 370, 80), (450, 80, 640, 80), (90, 80, 90, 168), (90, 212, 90, 300),
                       (330, 80, 330, 150), (330, 230, 330, 300), (510, 80, 510, 150), (510, 230, 510, 300),
                       (640, 80, 640, 168), (640, 212, 640, 300), (90, 300, 640, 300)]:
    c.line(x1, y1, x2, y2, stroke="#444441", sw=1.5)
c.circle(90, 190, 22, fill="#E6F1FB", stroke="#185FA5")
c.text(90, 184, "+", size=15, anchor="middle", color="#185FA5", weight="bold")
c.text(90, 205, "−", size=15, anchor="middle", color="#185FA5", weight="bold")
c.circle(640, 190, 22, fill="#E1F5EE", stroke="#0F6E56")
c.line(640, 204, 640, 178, stroke="#0F6E56", sw=1.8, arrow=True)
for x, y, w, h in [(190, 70, 80, 20), (370, 70, 80, 20), (320, 150, 20, 80), (500, 150, 20, 80)]:
    c.rect(x, y, w, h, fill="#FAEEDA", stroke="#854F0B", rx=3)
for x, y in [(150, 80), (330, 80), (510, 80), (330, 300), (510, 300)]:
    c.circle(x, y, 4, fill="#444441")
for x, name, v in [(150, "node 1", V[1]), (330, "node 2", V[2]), (510, "node 3", V[3])]:
    c.text(x, 30, name, size=13, anchor="middle", weight="bold")
    c.text(x, 48, f"{v:.3f} V", size=13, anchor="middle", color=BLUE, weight="bold")
c.text(58, 186, "100 V", size=13, anchor="end", weight="bold")
c.text(58, 202, f"{inj[1]:.3f} A", size=12, anchor="end", color=RED)
c.text(58, 218, f"{p_source:.1f} W", size=12, anchor="end", color=GREEN)
c.text(672, 186, "2 A", size=13, weight="bold")
c.text(672, 202, f"{p_pv:.1f} W", size=12, color=GREEN)
for x0, x1, (ka, kb), r in [(205, 255, (1, 2), 2), (385, 435, (2, 3), 3)]:
    c.line(x0, 104, x1, 104, stroke=RED, sw=2.2, arrow=True)
    c.text((x0 + x1) / 2, 122, f"{cur[(ka, kb)]:.3f} A", size=12, anchor="middle", color=RED, weight="bold")
    c.text((x0 + x1) / 2, 66, f"R{ka}{kb} = {r} Ω", size=12, anchor="middle", color=MUTED)
for x, key, nm, r in [(330, (2, 0), "R20", 10), (510, (3, 0), "R30", 20)]:
    c.line(x - 22, 160, x - 22, 215, stroke=RED, sw=2.2, arrow=True)
    c.text(x - 28, 192, f"{cur[key]:.3f} A", size=12, anchor="end", color=RED, weight="bold")
    c.text(x + 18, 192, f"{nm} = {r} Ω", size=12, color=MUTED)
c.text(365, 324, f"reference node 0 (V = 0) absorbs {-inj[0]:.3f} A", size=12, anchor="middle", color=MUTED)
c.text(360, 362, f"sources {p_source:.1f} W + {p_pv:.1f} W = heat in the four resistors {heat:.1f} W", size=13,
       anchor="middle", weight="bold")
c.save(HERE / "02_solved_network.svg")

# ---- Figure 2.4: superposition of node voltages ---------------------------------------------------------------
ch = Chart(640, 340, (0, 4), (0, 100), "", "node voltage (V)",
           "Figure 2.4: superposition: the voltages of two one-source scenarios add up", xticks=[], yticks=range(0, 101, 20),
           margin=(56, 20, 52, 40))
w = 0.6
for k, node in enumerate((2, 3)):
    x = 1 + 2 * k
    ch.bars([x], [V_A[node]], w, color=BLUE, label="only the 100 V source" if k == 0 else None)
    ch.bars([x], [V_B[node]], w, bottom=[V_A[node]], color=GREEN,
            label="only the 2 A injection" if k == 0 else None)
    ch.label(x, V_A[node] / 2, f"{V_A[node]:.3f} V", size=11, anchor="middle", color="#ffffff", dx=0, dy=4)
    ch.label(x + w / 2, V_A[node] + V_B[node] / 2, f"+ {V_B[node]:.3f} V", dx=8, dy=4, size=11, color=GREEN)
    ch.text(ch.X(x), ch.Y(V[node]) - 8, f"= {V[node]:.3f} V (both)", size=12, anchor="middle", weight="bold")
    ch.text(ch.X(x), ch.Y(0) + 18, f"node {node}", size=12, anchor="middle", weight="bold")
ch.legend(x=ch.X(1.42), y=ch.Y(60))
ch.save(HERE / "02_superposition.svg")

# ---- Figure 2.5: losses do not superpose ------------------------------------------------------------------------
ch = Chart(680, 340, (0, 4), (0, 800), "branch", "loss (W)",
           "Figure 2.5: adding the two scenarios' losses gives the wrong answer", xticks=[], yticks=range(0, 801, 100),
           margin=(56, 20, 20, 48))
for k, (name, s, actual) in enumerate(loss_rows):
    x = k + 0.5
    ch.bars([x - 0.19], [s], 0.34, color=GREY, label="sum of the two scenarios" if k == 0 else None)
    ch.bars([x + 0.19], [actual], 0.34, color=RED, label="actual (both sources together)" if k == 0 else None)
    ch.label(x - 0.19, s, f"{s:.1f}", dx=0, dy=-6, size=10, anchor="middle")
    ch.label(x + 0.19, actual, f"{actual:.1f}", dx=0, dy=-6, size=10, anchor="middle")
    ch.text(ch.X(x), ch.Y(0) + 16, name, size=12, anchor="middle", weight="bold")
ch.label(1.5, 340, "line 2–3: 42.1 W predicted, 9.3 W real", dx=0, dy=0, size=11, anchor="middle", color=MUTED)
ch.line(ch.X(1.5), ch.Y(320), ch.X(1.5), ch.Y(75), stroke=MUTED, sw=1.2, arrow=True)
ch.legend(x=ch.X(0.1), y=ch.Y(770))
ch.save(HERE / "02_losses_not_additive.svg")

# ---- Figure 2.6: the Thevenin equivalent behaves like the network -----------------------------------------
eq = Canvas(330, 320, "")
eq.text(165, 22, "A: the Thevenin equivalent of node 3", size=12, anchor="middle", weight="bold")
for x1, y1, x2, y2 in [(60, 90, 130, 90), (210, 90, 270, 90), (60, 90, 60, 158), (60, 202, 60, 270), (60, 270, 270, 270)]:
    eq.line(x1, y1, x2, y2, stroke="#444441", sw=1.5)
eq.circle(60, 180, 22, fill="#E6F1FB", stroke="#185FA5")
eq.text(60, 174, "+", size=15, anchor="middle", color="#185FA5", weight="bold")
eq.text(60, 195, "−", size=15, anchor="middle", color="#185FA5", weight="bold")
eq.rect(130, 80, 80, 20, fill="#FAEEDA", stroke="#854F0B", rx=3)
eq.circle(270, 90, 5, fill="#ffffff", stroke=INK)
eq.circle(270, 270, 5, fill="#ffffff", stroke=INK)
eq.text(92, 176, f"V_th = {V_th:.1f} V", size=12, weight="bold")
eq.text(170, 70, f"R_th = {R_th:.3f} Ω", size=12, anchor="middle", weight="bold")
eq.text(282, 94, "node 3", size=12)
eq.text(282, 274, "node 0", size=12)
eq.text(165, 300, f"short-circuit current I_sc = {I_sc:.3f} A", size=11, anchor="middle", color=MUTED)
ch = Chart(430, 320, (0, 55), (0, 10), "load resistance at node 3 (Ω)", "load current (A)", xticks=range(0, 56, 10),
           yticks=range(0, 11, 2), margin=(52, 16, 34, 46))
rl = np.geomspace(3.9, 55, 48)
ch.plot(rl, V_th / (R_th + rl), color=BLUE, sw=2.2, label="Thevenin: V_th / (R_th + R_load)")
ch.points([r for r, _ in checks], [i for _, i in checks], color=RED, r=5, label="full network (lesson's three loads)")
for r, i in checks:
    ch.label(r, i, f"{i:.3f} A", dx=8, dy=-8, size=11)
ch.text(ch.ml, 20, "B: same current for every load", size=12, weight="bold")
ch.legend(x=ch.X(14), y=ch.Y(9.2))
combine([(eq, 0, 0), (ch, 330, 0)], 760, 320,
        "Figure 2.6: node 3 seen as a Thevenin equivalent, and the check that it behaves like the network"
        ).save(HERE / "02_thevenin.svg")

# ---- Figure 2.7: maximum power is not maximum efficiency ----------------------------------------------------
rl = np.geomspace(0.5, 30, 60)
P = (V_th / (R_th + rl)) ** 2 * rl
eff = rl / (R_th + rl) * 100
ch = Chart(680, 360, (0, 30), (0, 400), "load resistance at node 3 (Ω)", "power to the load (W)",
           "Figure 2.7: power to the load and efficiency against the load resistance", xticks=range(0, 31, 5),
           yticks=range(0, 401, 100), margin=(62, 64, 20, 48))
ch.plot(rl, P, color=BLUE, sw=2.2, label="power to the load (left axis)")
ch.plot(rl, eff * 4, color=GREEN, sw=2.2, dash="6,4", label="efficiency R_load / (R_th + R_load) (right axis)")
for pct in range(0, 101, 25):
    y = ch.Y(pct * 4)
    ch.text(ch.w - ch.mr + 8, y + 4, f"{pct} %", size=11, color=MUTED)
ch.items.append(f'<text x="{ch.w - 12}" y="{(ch.mt + ch.h - ch.mb) / 2}" font-size="12" text-anchor="middle" '
                f'fill="#222222" transform="rotate(90 {ch.w - 12} {(ch.mt + ch.h - ch.mb) / 2})">efficiency (%)</text>')
ch.line(ch.X(R_th), ch.Y(0), ch.X(R_th), ch.Y(P_max), stroke=MUTED, sw=1, dash="3,3")
ch.points([R_th], [P_max], color=RED, r=5)
ch.label(R_th, P_max, f"max {P_max:.1f} W at R_load = R_th = {R_th:.2f} Ω, efficiency 50 %", dx=8, dy=-8, size=11)
assert np.isclose(R_th / (R_th + R_th), 0.5)
ch.legend(x=ch.X(12), y=ch.Y(150))
ch.save(HERE / "02_max_power.svg")

print("EE-1.2 figures written and checked")
