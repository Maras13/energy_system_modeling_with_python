"""Original figures for EE-3.1 (three-phase systems and per-unit values).

Every number in a figure is computed here with the lesson's own code (three-phase phasors, constant power, conductor
material, per-unit power flow with a transformer) and checked against the value the lesson prints. Figure 6.5 reads
the transformer standard types that ship with pandapower.
Run from anywhere:  python 00_foundations/figures/make_figures_06.py   (a few seconds)
"""
import sys
from pathlib import Path

import numpy as np
import pandapower as pp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from svgfig import INK, MUTED, PALETTE, Canvas, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE
PH = {"a": BLUE, "b": RED, "c": GREEN}

# ---- the lesson's code (copied from 06_ee3_1_three_phase_per_unit.ipynb) ------------------------------------------
f = 50.0
omega = 2 * np.pi * f
a = np.exp(2j * np.pi / 3)
V_ph = 230.0
Va, Vb, Vc = V_ph, V_ph * a**-1, V_ph * a
assert abs(Va + Vb + Vc) < 1e-12
V_ab = Va - Vb
assert round(abs(V_ab), 1) == 398.4 and round(np.angle(V_ab, deg=True), 1) == 30.0

Z = 10 + 15.708j
Ia, Ib, Ic = Va / Z, Vb / Z, Vc / Z
assert abs(Ia + Ib + Ic) < 1e-12                                    # neutral current
t = np.linspace(0, 1 / f, 20_000, endpoint=False)
wave = lambda P, tt=t: np.sqrt(2) * abs(P) * np.cos(omega * tt + np.angle(P))
p_single = wave(Va) * wave(Ia)
p_total = p_single + wave(Vb) * wave(Ib) + wave(Vc) * wave(Ic)
S3 = 3 * Va * np.conj(Ia)
assert np.allclose(p_total, S3.real)
assert (round(p_single.min()), round(p_single.max()), round(S3.real, 1)) == (-1315, 4367, 4576.9)
assert np.isclose(S3, abs(V_ab) ** 2 / np.conj(Z))

R1 = 1.0
R3 = 2 * R1
assert (3 / R3) / (2 / R1) == 0.75
P_test, V_test = 1.0, 1.0                                           # equal losses check, any units
assert np.isclose(2 * (P_test / V_test) ** 2 * R1, 3 * (P_test / (np.sqrt(3) * V_test)) ** 2 * R3)

S_base = 100.0


def numerical_jacobian(F, x, h=1e-7):
    return np.column_stack([(F(x + e) - F(x - e)) / (2 * h) for e in np.eye(len(x)) * h])


def power_flow_pu(Y, S_inj, tol=1e-12):
    n = len(Y)
    def F(x):
        V = np.r_[1.0, x[n - 1:]] * np.exp(1j * np.r_[0.0, x[:n - 1]])
        d = V * np.conj(Y @ V) - S_inj
        return np.r_[d.real[1:], d.imag[1:]]
    x = np.r_[np.zeros(n - 1), np.ones(n - 1)]
    for _ in range(30):
        if np.abs(F(x)).max() < tol:
            return np.r_[1.0, x[n - 1:]] * np.exp(1j * np.r_[0.0, x[:n - 1]])
        x = x + np.linalg.solve(numerical_jacobian(F, x), -F(x))
    raise RuntimeError("no convergence")


z_line_400 = (2 + 25j) / (400**2 / S_base)
z_line_110 = (1 + 4j) / (110**2 / S_base)
vk, vkr, S_rated = 0.12, 0.003, 250.0
z_trafo = (vkr + 1j * np.sqrt(vk**2 - vkr**2)) * S_base / S_rated
Y4 = np.zeros((4, 4), dtype=complex)
for i, j, z in [(0, 1, z_line_400), (1, 2, z_trafo), (2, 3, z_line_110)]:
    Y4[i, i] += 1 / z; Y4[j, j] += 1 / z; Y4[i, j] -= 1 / z; Y4[j, i] -= 1 / z
V4 = power_flow_pu(Y4, np.array([0, 0, 0, -(120 + 40j) / S_base]))
vm, va = np.abs(V4), np.angle(V4, deg=True)
assert [round(v, 6) for v in vm] == [1.0, 0.989648, 0.9634, 0.937948]
assert [round(v, 6) for v in va] == [0.0, -1.06155, -4.534201, -6.840532]
assert (round(z_trafo.imag, 3), round(z_line_400.imag, 3), round(z_line_110.imag, 3)) == (0.048, 0.016, 0.033)
assert round(vm[3] * 110, 1) == 103.2

std = pp.available_std_types(pp.create_empty_network(), "trafo").sort_values(["sn_mva", "vn_lv_kv"])
assert len(std) == 14 and std.vk_percent.min() == 4.0 and std.vk_percent.max() == 18.0


def combine(parts, width, height, title):
    c = Canvas(width, height, title)
    for part, dx, dy in parts:
        c.items.append(f'<g transform="translate({dx},{dy})">')
        c.items.extend(part.items)
        c.items.append("</g>")
    return c


def arrow(c, cx, cy, s, z0, z1, color, sw=2.6, dash=None):
    c.line(cx + z0.real * s, cy - z0.imag * s, cx + z1.real * s, cy - z1.imag * s, stroke=color, sw=sw, dash=dash,
           arrow=True)


def ang(z):
    return f"{np.angle(z, deg=True):.0f}°".replace("-", "−")


# ---- Figure 6.1: three phases in time and as phasors -------------------------------------------------------------
tms = np.linspace(0, 20, 61)
pa = Chart(450, 340, (0, 20), (-640, 400), "time (ms)", "voltage (V)", xticks=range(0, 21, 5),
           yticks=range(-400, 401, 200), margin=(62, 16, 34, 46))
for name, P in (("a", Va), ("b", Vb), ("c", Vc)):
    pa.plot(tms, wave(P, tms / 1000), color=PH[name], sw=1.8, label=f"v_{name}(t), 230 V RMS, {ang(P)}")
pa.plot(tms, wave(Va, tms / 1000) + wave(Vb, tms / 1000) + wave(Vc, tms / 1000), color=INK, sw=2.6,
        label="v_a + v_b + v_c = 0 at every instant")
pa.text(pa.ml, 20, "A: three voltages, a third of a period apart", size=12, weight="bold")
pa.legend(x=pa.X(0.6), y=pa.Y(-420))
pb = Canvas(310, 340, "")
cx, cy, s = 120, 175, 0.33
pb.line(cx - 110, cy, cx + 175, cy, stroke="#bbbbbb", sw=1)
pb.line(cx, cy + 110, cx, cy - 140, stroke="#bbbbbb", sw=1)
for name, P in (("a", Va), ("b", Vb), ("c", Vc)):
    arrow(pb, cx, cy, s, 0, P, PH[name])
arrow(pb, cx, cy, s, Va, Va - Vb, GREY, sw=1.6, dash="5,3")
arrow(pb, cx, cy, s, 0, V_ab, PURPLE, sw=2.8)
pb.text(cx + 230 * s - 4, cy + 16, "V_a", size=11, color=BLUE, weight="bold")
pb.text(cx + Vb.real * s - 8, cy - Vb.imag * s + 14, "V_b ∠ −120°", size=11, color=RED, anchor="middle")
pb.text(cx + Vc.real * s - 8, cy - Vc.imag * s - 6, "V_c ∠ +120°", size=11, color=GREEN, anchor="middle")
pb.text(cx + V_ab.real * s - 30, cy - V_ab.imag * s - 8, f"V_ab = V_a − V_b", size=11, color=PURPLE,
        weight="bold", anchor="middle")
mvb = Va - Vb / 2
pb.text(cx + mvb.real * s + 8, cy - mvb.imag * s + 10, "−V_b", size=10, color=GREY)
pb.text(155, 300, f"|V_ab| = √3 · 230 V = {abs(V_ab):.1f} V ∠ +30°", size=11, anchor="middle", color=PURPLE)
pb.text(155, 316, "(the \"400 V\" of 230/400 V)", size=10, anchor="middle", color=MUTED)
pb.text(155, 20, "B: phasors (230 V each)", size=12, anchor="middle", weight="bold")
combine([(pa, 0, 0), (pb, 450, 0)], 760, 340,
        "Figure 6.1: a balanced three-phase voltage in time and as phasors").save(HERE / "06_three_phase.svg")

# ---- Figure 6.2: a balanced star-connected load and its neutral ---------------------------------------------------
c = Canvas(760, 330, "Figure 6.2: a balanced star (wye) connected load: the three currents sum to zero in the neutral")
c.text(250, 22, "A: source, four wires, load", size=12, anchor="middle", weight="bold")
ys = {"a": 70, "b": 130, "c": 190}
for name, P_I in (("a", Ia), ("b", Ib), ("c", Ic)):
    y = ys[name]
    c.circle(60, y, 14, fill="#ffffff", stroke=PH[name])
    c.text(60, y + 5, "~", size=14, anchor="middle", color=PH[name], weight="bold")
    c.line(40, y, 46, y, stroke=INK, sw=1.4)
    c.line(30, y, 40, y, stroke=INK, sw=1.4)
    c.line(74, y, 330, y, stroke=PH[name], sw=2)
    c.line(140, y, 175, y, stroke=PH[name], sw=2.4, arrow=True)
    c.text(158, y - 12, f"I_{name} = {abs(P_I):.2f} A ∠ {np.angle(P_I, deg=True):.1f}°".replace("-", "−"), size=11,
           anchor="middle", color=PH[name])
    c.rect(330, y - 9, 70, 18, fill="#FAEEDA", stroke="#854F0B", rx=3)
    c.text(365, y + 4, "Z", size=11, anchor="middle")
    c.line(400, y, 430, y, stroke=INK, sw=1.4)
c.line(30, 70, 30, 250, stroke=INK, sw=1.4)
c.line(430, 70, 430, 250, stroke=INK, sw=1.4)
c.line(30, 250, 430, 250, stroke=MUTED, sw=2, dash="6,4")
c.text(230, 242, "neutral: I_N = I_a + I_b + I_c = 0 A", size=11, anchor="middle", color=INK, weight="bold")
c.text(30, 270, "star point", size=10, anchor="middle", color=MUTED)
c.text(430, 270, "star point", size=10, anchor="middle", color=MUTED)
c.text(250, 296, "Z = 10 + j15.7 Ω in each phase, 230 V phase-to-neutral", size=11, anchor="middle", color=MUTED)
cx, cy, s = 575, 95, 9.0
c.text(600, 22, "B: the currents add to zero", size=12, anchor="middle", weight="bold")
arrow(c, cx, cy, s, 0, Ia, BLUE)
arrow(c, cx, cy, s, Ia, Ia + Ib, RED)
arrow(c, cx, cy, s, Ia + Ib, Ia + Ib + Ic, GREEN)
c.circle(cx, cy, 4, fill=INK)
c.text(cx + Ia.real * s / 2 + 10, cy - Ia.imag * s / 2, "I_a", size=11, color=BLUE, weight="bold")
m = Ia + Ib / 2
c.text(cx + m.real * s, cy - m.imag * s + 18, "I_b", size=11, color=RED, anchor="middle", weight="bold")
m = Ia + Ib + Ic / 2
c.text(cx + m.real * s - 10, cy - m.imag * s, "I_c", size=11, color=GREEN, anchor="end", weight="bold")
c.text(cx + 8, cy - 6, "start = end", size=10, color=MUTED)
c.text(600, 296, "head to tail, the three arrows close: the sum is 0", size=11, anchor="middle", color=MUTED)
c.save(HERE / "06_star_load.svg")

# ---- Figure 6.3: constant three-phase power -----------------------------------------------------------------------
ch = Chart(680, 340, (0, 20), (-2000, 8000), "time (ms)", "power (W)",
           "Figure 6.3: power in each phase pulses, the three-phase total is constant", xticks=range(0, 21, 5),
           yticks=range(-2000, 8001, 2000), margin=(66, 20, 20, 48))
for name, P, I_ in (("a", Va, Ia), ("b", Vb, Ib), ("c", Vc, Ic)):
    ch.plot(tms, wave(P, tms / 1000) * wave(I_, tms / 1000), color=PH[name], sw=1.6, label=f"phase {name}" + (f": between {p_single.min():,.0f} W and {p_single.max():,.0f} W".replace("-", "−") if name == "a" else ""))
ch.plot([0, 20], [S3.real, S3.real], color=INK, sw=2.8, label=f"sum of the three phases: {S3.real:,.1f} W at every instant")
ch.plot([0, 20], [0, 0], color=MUTED, sw=1)
ch.legend(x=ch.X(0.4), y=ch.Y(7700))
ch.save(HERE / "06_constant_power.svg")

# ---- Figure 6.4: conductor material ---------------------------------------------------------------------------------
c = Canvas(720, 300, "Figure 6.4: the same power, voltage between conductors and losses: three-phase needs 75 % of the conductor material")
r1 = 34
for k, (title, n, area, R, I_txt, loss_txt) in enumerate([
        ("single-phase: 2 wires", 2, 1.0, "R₁", "I = P / V", "losses 2 · I² · R₁ = 2 P² R₁ / V²"),
        ("three-phase: 3 wires", 3, 0.5, "R₃ = 2 R₁", "I = P / (√3 · V)", "losses 3 · I² · R₃ = P² R₃ / V²")]):
    ox = 30 + 350 * k
    c.text(ox + 150, 26, title, size=12, anchor="middle", weight="bold")
    r = r1 * np.sqrt(area)
    for w in range(n):
        x = ox + 150 + (w - (n - 1) / 2) * 90
        c.circle(x, 100, r, fill="#E8D5B0", stroke="#854F0B")
    c.text(ox + 150, 160, f"each wire: resistance {R}, cross-section {'A' if area == 1 else 'A / 2'}", size=11,
           anchor="middle")
    c.text(ox + 150, 178, I_txt + ";  " + loss_txt, size=11, anchor="middle", color=MUTED)
    c.text(ox + 150, 206, f"material ∝ {n} × {'A' if area == 1 else 'A/2'} = {n * area:g} A", size=12,
           anchor="middle", color=BLUE, weight="bold")
c.line(360, 40, 360, 220, stroke="#dddddd", sw=1)
c.text(360, 252, "Equal losses need R₃ = 2 R₁, so each three-phase wire can have half the cross-section:", size=11,
       anchor="middle")
c.text(360, 270, "1.5 A / 2 A = 75 % of the material (and the neutral of a balanced load carries no current).",
       size=11, anchor="middle")
c.save(HERE / "06_conductors.svg")

# ---- Figure 6.6: the two-voltage-level network in per-unit --------------------------------------------------------
c = Canvas(760, 380, "Figure 6.6: the 400/110 kV example in per-unit on 100 MVA, and its voltage profile")
c.text(380, 22, "A: one-line diagram, every impedance in per-unit on S_base = 100 MVA", size=12, anchor="middle",
       weight="bold")
bx = [60, 260, 470, 680]
y0 = 90
for k, x in enumerate(bx):
    c.line(x, y0 - 26, x, y0 + 26, stroke=INK, sw=5)
c.circle(30, y0, 13, fill="#E6F1FB", stroke="#185FA5")
c.text(30, y0 + 5, "~", size=14, anchor="middle", color="#185FA5", weight="bold")
c.line(43, y0, 60, y0, stroke="#444441", sw=1.5)
for (x1, x2, z, name) in [(bx[0], bx[1], z_line_400, "400 kV line"), (bx[2], bx[3], z_line_110, "110 kV line")]:
    mid = (x1 + x2) / 2
    c.line(x1, y0, mid - 35, y0, stroke="#444441", sw=1.5)
    c.rect(mid - 35, y0 - 9, 70, 18, fill="#FAEEDA", stroke="#854F0B", rx=3)
    c.line(mid + 35, y0, x2, y0, stroke="#444441", sw=1.5)
    c.text(mid, y0 - 16, name, size=11, anchor="middle")
    c.text(mid, y0 + 26, f"{z.real:.5f} + j{z.imag:.5f} pu", size=10, anchor="middle", color=MUTED)
mid = (bx[1] + bx[2]) / 2
c.line(bx[1], y0, mid - 26, y0, stroke="#444441", sw=1.5)
c.circle(mid - 10, y0, 16, fill="none", stroke=PURPLE)
c.circle(mid + 10, y0, 16, fill="none", stroke=PURPLE)
c.line(mid + 26, y0, bx[2], y0, stroke="#444441", sw=1.5)
c.text(mid, y0 - 22, "250 MVA 400/110 kV transformer", size=11, anchor="middle", color=PURPLE)
c.text(mid, y0 + 32, f"in pu: ratio 1 : 1, z = {z_trafo.real:.4f} + j{z_trafo.imag:.4f} pu", size=10,
       anchor="middle", color=PURPLE)
c.text(mid, y0 + 46, "(12 % on 250 MVA × 100 / 250)", size=10, anchor="middle", color=MUTED)
c.line(bx[3], y0, bx[3] + 40, y0, stroke="#444441", sw=1.5)
c.line(bx[3] + 40, y0, bx[3] + 40, y0 + 30, stroke=RED, sw=2.4, arrow=True)
c.text(bx[3] + 48, y0 + 46, "120 MW + j40 Mvar", size=10, anchor="end", color=RED)
c.text((bx[0] + bx[1]) / 2, 160, "zone 1: V_base = 400 kV, Z_base = 1600 Ω", size=10, anchor="middle", color=MUTED)
c.text((bx[2] + bx[3]) / 2, 160, "zone 2: V_base = 110 kV, Z_base = 121 Ω", size=10, anchor="middle", color=MUTED)
pb = Chart(760, 200, (-0.5, 3.5), (0.92, 1.01), "", "voltage (pu)", xticks=[], yticks=[0.92, 0.94, 0.96, 0.98, 1.0],
           margin=(70, 30, 10, 30), yfmt="{:.2f}")
pb.plot(range(4), vm, color=BLUE, sw=2.2)
pb.points(range(4), vm, color=BLUE, r=5)
kv = [400, 400, 110, 110]
names = ["400 kV slack", "transformer HV", "transformer LV", "110 kV load"]
for k in range(4):
    pb.label(k, vm[k], f"{vm[k]:.4f} pu = {vm[k] * kv[k]:.1f} kV, {va[k]:.2f}°".replace("-", "−"),
             dx=-8 if k == 3 else 8, dy=18 if k == 3 else -10, size=10, anchor="end" if k == 3 else "start")
    pb.text(pb.X(k), pb.h - 12, names[k], size=11, anchor="middle", color=MUTED)
drops = -np.diff(vm)
for k in range(3):
    pb.label(k + 0.5, (vm[k] + vm[k + 1]) / 2, f"−{drops[k]:.4f}", dx=0, dy=18, size=10, anchor="middle",
             color=RED if k == 1 else MUTED)
assert drops.argmax() == 1                                                  # largest drop across the transformer
combine([(c, 0, 0), (pb, 0, 180)], 760, 380,
        "Figure 6.6: the 400/110 kV example in per-unit on 100 MVA, and its voltage profile").save(
    HERE / "06_per_unit_network.svg")

# ---- Figure 6.5: transformer short-circuit voltages in pandapower's standard types -------------------------------
rows = list(std.itertuples())
ch = Chart(720, 440, (0, 20), (-0.6, len(rows) - 0.4), "short-circuit voltage v_k (% of rated voltage, = per-unit × 100 on own rating)",
           "", "Figure 6.5: transformer short-circuit voltages in pandapower's standard library",
           xticks=range(0, 21, 4), yticks=[], margin=(160, 20, 40, 50))
ch.items.append(f'<rect x="{ch.X(8):.1f}" y="{ch.mt}" width="{ch.X(15) - ch.X(8):.1f}" '
                f'height="{ch.h - ch.mt - ch.mb}" fill="#EEF4E8"/>')
for k, r in enumerate(rows):
    yk = len(rows) - 1 - k
    color = ORANGE if r.vn_hv_kv <= 20 else (BLUE if r.vn_hv_kv == 110 else PURPLE)
    ch.bars([r.vk_percent / 2], [0.6], r.vk_percent, color=color, bottom=[yk - 0.3])
    ch.text(ch.ml - 6, ch.Y(yk) + 4, r.Index, size=10, anchor="end")
    ch.label(r.vk_percent, yk, f"{r.vk_percent:g} %", dx=4, dy=4, size=10)
ch.plot([12, 12], [-0.6, len(rows) - 0.4], color=RED, sw=1.6, dash="5,3")
ch.label(12, len(rows) - 0.4, "lesson's transformer: 12 %", dx=4, dy=-8, size=10, color=RED)
ch.label(8, len(rows) - 0.4, "lesson's band 8–15 %", dx=-4, dy=-8, size=10, color=GREEN, anchor="end")
for k, (col, txt) in enumerate([(ORANGE, "distribution, 10–20 kV / 0.4 kV"), (BLUE, "110 kV / 10–20 kV"),
                                 (PURPLE, "transmission, 220–380 kV / 110 kV")]):
    yy = ch.Y(len(rows) - 2) + k * 18
    ch.items.append(f'<rect x="{ch.X(12.6):.1f}" y="{yy - 9:.1f}" width="12" height="10" fill="{col}"/>')
    ch.text(ch.X(12.6) + 17, yy, txt, size=10)
ch.save(HERE / "06_trafo_vk.svg")

print("EE-3.1 figures written and checked")
