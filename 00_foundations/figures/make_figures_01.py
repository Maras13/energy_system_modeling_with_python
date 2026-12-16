"""Original figures for EE-1.1 (circuits from zero).

Every number in a figure is computed here with the lesson's own code (energy, line losses, nodal analysis,
validation) and checked against the value the lesson prints. Run from anywhere:
python 00_foundations/figures/make_figures_01.py   (under a second)
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from svgfig import INK, MUTED, PALETTE, Canvas, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE

# ---- the lesson's numbers (copied from 01_ee1_circuits_from_zero.ipynb) ----------------------------------
plant_MW, hours = 400, 6
energy_MWh = plant_MW * hours
assert energy_MWh == 2400


def line_loss_MW(power_MW, voltage_kV, resistance_ohm):
    current_A = power_MW * 1e6 / (voltage_kV * 1e3)
    return current_A**2 * resistance_ohm / 1e6


losses = {kv: line_loss_MW(100, kv, 10) for kv in (110, 220, 400)}
assert [round(v, 2) for v in losses.values()] == [8.26, 2.07, 0.62]
currents = {kv: 100e6 / (kv * 1e3) for kv in losses}
assert [round(v, 2) for v in currents.values()] == [909.09, 454.55, 250.0]
assert np.isclose(losses[110] / line_loss_MW(100, 220, 10), 4.0)          # double the voltage: a quarter of the loss

G = np.array([[0.75, -0.50], [-0.50, 0.75]])
I = np.array([3.0, 0.0])
V1, V2 = np.linalg.solve(G, I)
assert np.allclose([V1, V2], [7.2, 4.8])
assert np.isclose(G[0, 0], 1 / 4 + 1 / 2) and np.isclose(G[0, 1], -1 / 2) and np.allclose(G, G.T)
I_10, I_12, I_20 = V1 / 4, (V1 - V2) / 2, V2 / 4
assert np.allclose([I_10, I_12, I_20], [1.8, 1.2, 1.2])
assert np.isclose(I_10 + I_12, 3.0) and np.isclose(I_12, I_20)                   # KCL at nodes 1 and 2
heat = {"R10": I_10**2 * 4, "R12": I_12**2 * 2, "R20": I_20**2 * 4}
assert np.allclose(list(heat.values()), [12.96, 2.88, 5.76])
p_source = V1 * 3.0
assert np.isclose(p_source, sum(heat.values())) and np.isclose(p_source, 21.6)
loop = {"node 1 → node 2": V1 - V2, "node 2 → reference": V2 - 0.0, "reference → node 1": 0.0 - V1}
assert np.allclose(list(loop.values()), [2.4, 4.8, -7.2]) and np.isclose(sum(loop.values()), 0.0)   # KVL


def combine(parts, width, height, title):
    # Place several Charts/Canvases side by side in one SVG.
    c = Canvas(width, height, title)
    for part, dx, dy in parts:
        c.items.append(f'<g transform="translate({dx},{dy})">')
        c.items.extend(part.items)
        c.items.append("</g>")
    return c


# ---- Figure 1.1: power is a rate, energy is the area under it -------------------------------------------
panels = []
for k, (mw, h, col) in enumerate([(plant_MW, hours, BLUE), (plant_MW / 2, 2 * hours, ORANGE)]):
    ch = Chart(380, 300, (0, 14), (0, 500), "time (h)", "power (MW)", xticks=range(0, 15, 2),
               yticks=range(0, 501, 100), margin=(62, 16, 34, 46))
    x0, x1, yt, yb = ch.X(0), ch.X(h), ch.Y(mw), ch.Y(0)
    ch.items.append(f'<rect x="{x0:.1f}" y="{yt:.1f}" width="{x1 - x0:.1f}" height="{yb - yt:.1f}" fill="{col}" '
                    f'fill-opacity="0.25"/>')
    ch.plot([0, h, h], [mw, mw, 0], color=col, sw=2.4)
    ch.plot([h, 14], [0, 0], color=col, sw=2.4)
    ch.text((x0 + x1) / 2, (yt + yb) / 2 - 4, f"{mw:.0f} MW × {h} h", size=12, anchor="middle", weight="bold")
    ch.text((x0 + x1) / 2, (yt + yb) / 2 + 13, f"= {mw * h:,.0f} MWh", size=12, anchor="middle", weight="bold")
    ch.text(ch.ml, 20, ["A: the lesson's plant", "B: half the power, twice as long"][k], size=12, weight="bold")
    assert mw * h == energy_MWh
    panels.append((ch, 380 * k, 0))
c = combine(panels, 760, 300, "Figure 1.1: the same energy (2,400 MWh) delivered at two different powers")
c.save(HERE / "01_power_energy.svg")

# ---- Figure 1.2: line losses fall with the square of the voltage ------------------------------------------
ch = Chart(680, 360, (100, 420), (0, 10), "transmission voltage (kV)", "loss (% of the 100 MW delivered)",
           "Figure 1.2: I²R loss when 100 MW is sent through a 10 Ω line", xticks=range(100, 421, 40),
           yticks=range(0, 11, 2), margin=(62, 20, 20, 48))
kvs = np.linspace(100, 420, 161)
ch.plot(kvs, [line_loss_MW(100, v, 10) for v in kvs], color=BLUE, sw=2.2, label="loss = (P / V)² · R")
ch.points(list(losses), list(losses.values()), color=RED, r=5, label="the lesson's three voltages")
offs = {110: (10, -4), 220: (10, -10), 400: (-8, -14)}
for kv, loss in losses.items():
    dx, dy = offs[kv]
    ch.label(kv, loss, f"{kv} kV: {currents[kv]:,.0f} A, {loss:.2f} %", dx=dx, dy=dy, size=11,
             anchor="end" if dx < 0 else "start")
ch.line(ch.X(116), ch.Y(7.7), ch.X(212), ch.Y(2.5), stroke=MUTED, sw=1.2, dash="4,3", arrow=True)
ch.text(ch.X(178), ch.Y(5.6), "double the voltage (110 → 220 kV):", size=11, color=MUTED)
ch.text(ch.X(178), ch.Y(5.6) + 15, "half the current, a quarter of the loss", size=11, color=MUTED)
ch.legend(x=ch.X(300), y=ch.Y(9.6))
ch.save(HERE / "01_line_losses.svg")

# ---- Figure 1.3: Kirchhoff's two laws on the worked example ---------------------------------------------------
c = Canvas(780, 330, "Figure 1.3: Kirchhoff's current law at node 1 and voltage law around one loop of the worked example")
c.text(190, 24, "KCL: what flows into a node flows out", size=13, anchor="middle", weight="bold")
nx, ny = 190, 165
c.circle(nx, ny, 9, fill=INK)
c.text(nx - 14, ny + 26, "node 1", size=12, anchor="end", weight="bold")
c.line(nx - 150, ny, nx - 14, ny, stroke=GREEN, sw=3, arrow=True)
c.text(nx - 82, ny - 10, "3 A in (source)", size=12, anchor="middle", color=GREEN)
c.line(nx + 14, ny, nx + 150, ny, stroke=RED, sw=3, arrow=True)
c.text(nx + 82, ny - 10, f"{I_12:.1f} A out", size=12, anchor="middle", color=RED)
c.text(nx + 82, ny + 20, "to node 2 (via R12)", size=11, anchor="middle", color=MUTED)
c.line(nx, ny + 14, nx, ny + 100, stroke=RED, sw=3, arrow=True)
c.text(nx + 10, ny + 70, f"{I_10:.1f} A out", size=12, color=RED)
c.text(nx + 10, ny + 86, "to the reference (via R10)", size=11, color=MUTED)
c.text(190, 312, f"in = out:  3 A = {I_10:.1f} A + {I_12:.1f} A", size=13, anchor="middle", weight="bold")

c.text(585, 24, "KVL: voltage differences round a loop add to 0", size=13, anchor="middle", weight="bold")
pts = {"node 1": (480, 90), "node 2": (690, 90), "reference": (585, 260)}
vals = {"node 1": V1, "node 2": V2, "reference": 0.0}
order = ["node 1", "node 2", "reference", "node 1"]
for a, b in zip(order, order[1:]):
    (xa, ya), (xb, yb) = pts[a], pts[b]
    sx, sy = xa + 0.12 * (xb - xa), ya + 0.12 * (yb - ya)
    ex, ey = xa + 0.88 * (xb - xa), ya + 0.88 * (yb - ya)
    c.line(sx, sy, ex, ey, stroke=PURPLE, sw=2.4, arrow=True)
labs = [(585, 78, "middle", f"V₁ − V₂ = +{loop['node 1 → node 2']:.1f} V"),
        (652, 182, "start", f"V₂ − 0 = +{loop['node 2 → reference']:.1f} V"),
        (518, 182, "end", f"0 − V₁ = −{-loop['reference → node 1']:.1f} V")]
for x, y, anc, s in labs:
    c.text(x, y, s, size=12, anchor=anc, color=PURPLE)
for name, (x, y) in pts.items():
    c.circle(x, y, 8, fill=INK)
    c.text(x, y + (26 if name == "reference" else -14), f"{name} ({vals[name]:.1f} V)", size=12, anchor="middle",
           weight="bold")
c.text(585, 312, f"sum: +{V1 - V2:.1f} + {V2:.1f} − {V1:.1f} = 0 V", size=13, anchor="middle", weight="bold")
c.line(390, 40, 390, 300, stroke="#dddddd", sw=1)
c.save(HERE / "01_kirchhoff.svg")

# ---- Figure 1.4 is the existing circuit drawing (images/ee1_two_node_circuit.svg) ----------------------------

# ---- Figure 1.5: the conductance matrix and what each entry means ----------------------------------------------
c = Canvas(760, 300, "Figure 1.5: how the conductance matrix G is built from the circuit")
cell, gx, gy = 96, 70, 70
entries = [[("0.75", "1/4 + 1/2", BLUE), ("−0.50", "−1/2", RED)], [("−0.50", "−1/2", RED), ("0.75", "1/4 + 1/2", BLUE)]]
fills = {BLUE: "#e3eef8", RED: "#fbe5e8"}
for i in range(2):
    for j in range(2):
        val, how, col = entries[i][j]
        x, y = gx + j * cell, gy + i * cell
        c.rect(x, y, cell, cell, fill=fills[col], stroke="#ffffff", sw=3, rx=2)
        c.text(x + cell / 2, y + cell / 2, val, size=18, anchor="middle", weight="bold", color=col)
        c.text(x + cell / 2, y + cell / 2 + 20, how, size=11, anchor="middle", color=MUTED)
c.text(gx + cell, gy - 14, "G (S)", size=14, anchor="middle", weight="bold")
c.text(gx + 2 * cell + 22, gy + cell + 6, "·", size=28, anchor="middle")
for i, s in enumerate(["V₁", "V₂"]):
    c.rect(gx + 2 * cell + 44, gy + i * cell, 60, cell, fill="#f2f2f2", stroke="#ffffff", sw=3, rx=2)
    c.text(gx + 2 * cell + 74, gy + i * cell + cell / 2 + 6, s, size=17, anchor="middle", weight="bold")
c.text(gx + 2 * cell + 74, gy - 14, "V (V)", size=14, anchor="middle", weight="bold")
c.text(gx + 2 * cell + 128, gy + cell + 6, "=", size=24, anchor="middle")
for i, s in enumerate(["3", "0"]):
    c.rect(gx + 2 * cell + 152, gy + i * cell, 60, cell, fill="#e6f4f1", stroke="#ffffff", sw=3, rx=2)
    c.text(gx + 2 * cell + 182, gy + i * cell + cell / 2 + 6, s, size=17, anchor="middle", weight="bold", color=GREEN)
c.text(gx + 2 * cell + 182, gy - 14, "I (A)", size=14, anchor="middle", weight="bold")
tx = 560
notes = [(BLUE, "diagonal:", "the sum of all conductances", "connected to that node"),
         (RED, "off-diagonal:", "minus the conductance", "between the two nodes"),
         (GREEN, "right-hand side:", "current injected", "into each node")]
for k, (col, a, b, d) in enumerate(notes):
    y = 84 + 62 * k
    c.rect(tx, y - 11, 14, 14, fill=col, stroke="none", rx=2)
    c.text(tx + 22, y, a, size=12, weight="bold", color=col)
    c.text(tx + 22, y + 16, b, size=12)
    c.text(tx + 22, y + 32, d, size=12)
c.text(380, 286, f"Solution: V₁ = {V1:.1f} V, V₂ = {V2:.1f} V. G is symmetric; in a large grid most entries are 0. "
       "Module 04 calls it the Y-bus.", size=11, anchor="middle", color=MUTED)
c.save(HERE / "01_conductance_matrix.svg")

# ---- Figure 1.6: the solved circuit (same layout as Figure 1.4) ---------------------------------------------
c = Canvas(680, 380, "Figure 1.6: the solved circuit: node voltages, branch currents and the heat in each resistor")
for x1, y1, x2, y2 in [(120, 80, 370, 80), (450, 80, 520, 80), (120, 80, 120, 168), (120, 212, 120, 300),
                       (300, 80, 300, 150), (300, 230, 300, 300), (520, 80, 520, 150), (520, 230, 520, 300),
                       (120, 300, 520, 300)]:
    c.line(x1, y1, x2, y2, stroke="#444441", sw=1.5)
c.circle(120, 190, 22, fill="#E1F5EE", stroke="#0F6E56")
c.line(120, 204, 120, 178, stroke="#0F6E56", sw=1.8, arrow=True)
for x, y, w, h in [(370, 70, 80, 20), (290, 150, 20, 80), (510, 150, 20, 80)]:
    c.rect(x, y, w, h, fill="#FAEEDA", stroke="#854F0B", rx=3)
for x, y in [(300, 80), (520, 80), (300, 300), (520, 300)]:
    c.circle(x, y, 4, fill="#444441")
c.text(86, 186, "3 A", size=14, anchor="end", weight="bold")
c.text(86, 202, f"{p_source:.1f} W", size=12, anchor="end", color=GREEN)
c.text(300, 40, "node 1", size=14, anchor="middle", weight="bold")
c.text(300, 58, f"V₁ = {V1:.1f} V", size=13, anchor="middle", color=BLUE, weight="bold")
c.text(545, 76, "node 2", size=14, weight="bold")
c.text(545, 94, f"V₂ = {V2:.1f} V", size=13, color=BLUE, weight="bold")
c.text(320, 330, "reference node 0 (V = 0)", size=13, anchor="middle", color=MUTED)
c.line(385, 104, 435, 104, stroke=RED, sw=2.2, arrow=True)
c.text(410, 122, f"{I_12:.1f} A", size=12, anchor="middle", color=RED, weight="bold")
c.text(410, 58, f"R12 = 2 Ω: {heat['R12']:.2f} W", size=12, anchor="middle", color=ORANGE)
for x, cur, r, nm in [(300, I_10, 4, "R10"), (520, I_20, 4, "R20")]:
    c.line(x - 22, 160, x - 22, 215, stroke=RED, sw=2.2, arrow=True)
    c.text(x - 28, 192, f"{cur:.1f} A", size=12, anchor="end", color=RED, weight="bold")
    c.text(x + 18, 186, f"{nm} = {r} Ω", size=12)
    c.text(x + 18, 202, f"{heat[nm]:.2f} W", size=12, color=ORANGE)
c.text(340, 362, f"source {V1:.1f} V × 3 A = {p_source:.1f} W  =  heat {heat['R10']:.2f} + {heat['R12']:.2f} + "
       f"{heat['R20']:.2f} W", size=13, anchor="middle", weight="bold")
c.save(HERE / "01_solved_circuit.svg")

print("EE-1.1 figures written and checked")
