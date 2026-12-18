"""Original figures for EE-3.2 (transmission line models: capacitance, line charging, Ferranti effect, SIL).

Every number in a figure is computed here with the lesson's own code (nominal pi model, ABCD matrices, charging,
Ferranti rise, surge impedance loading, exact long-line model) and checked against the value the lesson prints.
Figure 7.1 reads the line standard types that ship with pandapower; Figure 7.5 reruns the lesson's pandapower case.
Run from anywhere:  python 00_foundations/figures/make_figures_07.py   (a few seconds)
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandapower as pp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
from svgfig import INK, MUTED, PALETTE, Canvas, Chart  # noqa: E402

warnings.filterwarnings("ignore", category=FutureWarning)
BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE

# ---- the lesson's code (copied from 07_ee3_2_transmission_line_models.ipynb) ------------------------------------
omega = 2 * np.pi * 50.0
r, x, c = 0.03, 0.30, 12e-9
V_kV = 400.0


def nominal_pi(length_km, r=r, x=x, c=c):
    return (r + 1j * x) * length_km, 1j * omega * c * length_km


def abcd_pi(Z, Y):
    A = 1 + Z * Y / 2
    return np.array([[A, Z], [Y * (1 + Z * Y / 4), A]])


Z300, Y300 = nominal_pi(300)
M = abcd_pi(Z300, Y300)
assert np.isclose(np.linalg.det(M), 1.0)
assert (round(Y300.imag * 1e3, 3), round(M[0, 0].real, 5), round(M[0, 0].imag, 5)) == (1.131, 0.94911, 0.00509)

charging = {(400, 100): 60.32, (400, 300): 180.96, (400, 600): 361.91}
for (V, L), q in charging.items():
    assert round(V**2 * omega * 12e-9 * L, 2) == q
assert round(110**2 * omega * 200e-9 * 50, 2) == 38.01
km_equal = 50 * 200 / 12                                   # 110 kV overhead km with the same charging as the cable
assert round(km_equal, -1) == 830 and round(200 / 12) == 17

Z_c = np.sqrt((r + 1j * x) / (1j * omega * c))
SIL = V_kV**2 / abs(Z_c)
assert (round(abs(Z_c)), round(SIL)) == (283, 566)
gamma = np.sqrt((r + 1j * x) * (1j * omega * c))


def abcd_exact(length):
    gl = gamma * length
    return np.array([[np.cosh(gl), Z_c * np.sinh(gl)], [np.sinh(gl) / Z_c, np.cosh(gl)]])


def abcd_chain(length, n_sections):
    return np.linalg.matrix_power(abcd_pi(*nominal_pi(length / n_sections)), n_sections)


ferr_pi = {L: abs(1 / abcd_pi(*nominal_pi(L))[0, 0]) for L in (100, 300, 600)}
assert [round(v, 4) for v in ferr_pi.values()] == [1.0057, 1.0536, 1.2552]
ferr_exact = {L: abs(1 / abcd_exact(L)[0, 0]) for L in (100, 300, 600)}
assert [round(v, 5) for v in ferr_exact.values()] == [1.00568, 1.05314, 1.24471]
err1 = {L: 100 * (ferr_pi[L] - ferr_exact[L]) / ferr_exact[L] for L in (100, 300, 600)}
assert [round(v, 5) for v in err1.values()] == [0.00053, 0.04483, 0.84255]


def one_line(length, P=None, r_km=r):
    net = pp.create_empty_network()
    b1, b2 = pp.create_bus(net, vn_kv=400), pp.create_bus(net, vn_kv=400)
    pp.create_ext_grid(net, b1, vm_pu=1.0)
    pp.create_line_from_parameters(net, b1, b2, length_km=length, r_ohm_per_km=r_km, x_ohm_per_km=x,
                                   c_nf_per_km=c * 1e9, max_i_ka=5.0)
    if P is not None:
        pp.create_load(net, b2, p_mw=P, q_mvar=0.0)
    pp.runpp(net, numba=False)
    return net.res_bus.vm_pu[b2], net.res_ext_grid.q_mvar[0]


pp_ferr = {L: one_line(L) for L in (100, 300, 600)}
assert all(np.isclose(pp_ferr[L][0], ferr_pi[L], atol=1e-8) for L in pp_ferr)
assert [round(-pp_ferr[L][1], 4) for L in pp_ferr] == [60.4901, 185.8047, 408.0175]

sil_loads = np.arange(0, 901, 25)
sil_curve = np.array([one_line(300, P, r_km=0.0) for P in sil_loads])
table = {P: one_line(300, P, r_km=0.0) for P in (200, 400, 566, 700, 900)}
assert [round(table[P][0], 3) for P in table] == [1.048, 1.028, 0.999, 0.961, 0.842]
assert [round(table[P][1], 3) for P in table] == [-164.203, -96.091, 4.571, 128.546, 491.646]

std = pp.available_std_types(pp.create_empty_network(), "line")
ol, cs = std[std.type == "ol"], std[std.type == "cs"]
assert (len(ol), len(cs)) == (32, 19)
assert (ol.c_nf_per_km.min(), ol.c_nf_per_km.max(), cs.c_nf_per_km.min(), cs.c_nf_per_km.max()) == (8.0, 14.6, 112.0, 456.0)
cs110 = cs[cs.index.str.contains("110 kV")]
assert (cs110.c_nf_per_km.min(), cs110.c_nf_per_km.max()) == (112.0, 144.0)
ol110 = ol[ol.index.str.endswith(" 110.0")]
assert (ol110.c_nf_per_km.min(), ol110.c_nf_per_km.max()) == (8.0, 9.95)
assert (round(112 / 9.95), round(144 / 8)) == (11, 18)
ol380 = std.loc["490-AL1/64-ST1A 380.0"]
assert (ol380.r_ohm_per_km, ol380.x_ohm_per_km, ol380.c_nf_per_km) == (0.059, 0.253, 11.0)


def combine(parts, width, height, title):
    cv = Canvas(width, height, title)
    for part, dx, dy in parts:
        cv.items.append(f'<g transform="translate({dx},{dy})">')
        cv.items.extend(part.items)
        cv.items.append("</g>")
    return cv


def minus(s):
    return s.replace("-", "−")


# ---- Figure 7.1: capacitance per km of overhead lines and cables -------------------------------------------------
ch = Chart(720, 300, (0.6, 2.85), (-0.8, 1.8), "capacitance per km (nF/km, log scale)", "",
           "Figure 7.1: capacitance per km of pandapower's 51 standard line types", xticks=[], yticks=[],
           margin=(130, 20, 40, 50))
for v in (5, 10, 20, 50, 100, 200, 500):
    X = ch.X(np.log10(v))
    ch.line(X, ch.mt, X, ch.h - ch.mb, stroke="#e3e3e3", sw=1)
    ch.text(X, ch.h - ch.mb + 16, str(v), size=11, anchor="middle", color=MUTED)
rng = np.random.default_rng(7)
for yk, (df, col, name) in enumerate([(cs, ORANGE, "cables (19)"), (ol, BLUE, "overhead lines (32)")]):
    jitter = rng.uniform(-0.25, 0.25, len(df))
    ch.points(np.log10(df.c_nf_per_km.to_numpy()), yk + jitter, color=col, r=4)
    ch.text(ch.ml - 8, ch.Y(yk) + 4, name, size=12, anchor="end", color=col, weight="bold")
ch.plot([np.log10(12)] * 2, [0.55, 1.45], color=RED, sw=2, dash="5,3")
ch.label(np.log10(12), 1.45, "lesson, 400 kV overhead: 12", dx=4, dy=-4, size=10, color=RED)
ch.plot([np.log10(200)] * 2, [-0.45, 0.45], color=RED, sw=2, dash="5,3")
ch.label(np.log10(200), 0.45, "lesson, 110 kV cable: 200", dx=4, dy=-4, size=10, color=RED)
ch.label(np.log10(112), -0.45, "110 kV cables: 112–144", dx=-4, dy=16, size=10, color=MUTED, anchor="middle")
ch.label(np.log10(11), 0.55, "8–14.6", dx=-14, dy=16, size=10, color=MUTED, anchor="middle")
ch.text(ch.ml, 24, "every cable type has at least 7 times the capacitance of every overhead type", size=11,
        color=MUTED)
ch.save(HERE / "07_capacitance_types.svg")

# ---- Figure 7.2: the nominal pi model ----------------------------------------------------------------------------
cv = Canvas(720, 300, "Figure 7.2: the nominal π model of the 300 km, 400 kV line")
y_top, y_bot = 80, 210
xs, xr = 120, 600
cv.line(xs - 60, y_top, xs, y_top, stroke=INK, sw=1.6)
cv.line(xs, y_top, 290, y_top, stroke=INK, sw=1.6)
cv.rect(290, y_top - 14, 140, 28, fill="#FAEEDA", stroke="#854F0B", rx=3)
cv.text(360, y_top + 5, "Z = (r + jx) · ℓ", size=12, anchor="middle")
cv.line(430, y_top, xr + 60, y_top, stroke=INK, sw=1.6)
cv.line(xs - 60, y_bot, xr + 60, y_bot, stroke=INK, sw=1.6)
for xx, side in ((xs, "sending end"), (xr, "receiving end")):
    cv.circle(xx, y_top, 4)
    cv.line(xx, y_top, xx, 125, stroke=INK, sw=1.6)
    cv.rect(xx - 30, 125, 60, 40, fill="#E6F1FB", stroke="#185FA5", rx=3)
    cv.text(xx, 150, "Y / 2", size=12, anchor="middle", color="#185FA5", weight="bold")
    cv.line(xx, 165, xx, y_bot, stroke=INK, sw=1.6)
    cv.circle(xx, y_bot, 4)
    cv.text(xx, 34, side, size=12, anchor="middle", weight="bold")
cv.text(xs - 70, (y_top + y_bot) / 2 + 4, "V_s", size=13, anchor="end", weight="bold")
cv.text(xr + 70, (y_top + y_bot) / 2 + 4, "V_r", size=13, weight="bold")
cv.line(xs - 50, y_top - 18, xs - 15, y_top - 18, stroke=GREEN, sw=2, arrow=True)
cv.text(xs - 32, y_top - 24, "I_s", size=11, anchor="middle", color=GREEN)
cv.line(xr + 15, y_top - 18, xr + 50, y_top - 18, stroke=GREEN, sw=2, arrow=True)
cv.text(xr + 32, y_top - 24, "I_r", size=11, anchor="middle", color=GREEN)
cv.text(360, y_top - 22, f"300 km: Z = {Z300.real:.0f} + j{Z300.imag:.0f} Ω", size=11, anchor="middle", color=MUTED)
cv.text(360, 150, f"Y = jωc · ℓ = j{Y300.imag * 1e3:.3f} mS, half at each end (j{Y300.imag / 2 * 1e3:.3f} mS)",
        size=11, anchor="middle", color="#185FA5")
cv.text(360, 244, "V_s = A · V_r + B · I_r,   I_s = C · V_r + D · I_r", size=12, anchor="middle")
cv.text(360, 266, f"A = D = 1 + ZY/2 = {M[0, 0].real:.5f} + j{M[0, 0].imag:.5f},   B = Z,   C = Y (1 + ZY/4)",
        size=11, anchor="middle", color=MUTED)
cv.text(360, 286, "check: A·D − B·C = 1", size=11, anchor="middle", color=MUTED)
cv.save(HERE / "07_pi_model.svg")

# ---- Figure 7.3: charging power against length -------------------------------------------------------------------
L = np.linspace(0, 900, 31)
ch = Chart(680, 340, (0, 900), (0, 700), "line length (km)", "charging reactive power (Mvar)",
           "Figure 7.3: reactive power produced by a line's capacitance, Q ≈ V² · ωc · ℓ", xticks=range(0, 901, 100),
           yticks=range(0, 701, 100), margin=(66, 20, 20, 48))
ch.plot(L, 400**2 * omega * 12e-9 * L, color=BLUE, sw=2.2, label="400 kV overhead, 12 nF/km")
ch.plot(L, 110**2 * omega * 200e-9 * L, color=ORANGE, sw=2.2, label="110 kV cable, 200 nF/km")
ch.plot(L, 110**2 * omega * 12e-9 * L, color=GREY, sw=1.8, dash="5,3", label="110 kV overhead, 12 nF/km")
ch.points([100, 300, 600], [charging[(400, k)] for k in (100, 300, 600)], color=BLUE, r=4.5)
for k in (100, 300, 600):
    ch.label(k, charging[(400, k)], f"{charging[(400, k)]:.0f} Mvar", dx=8, dy=14, size=10, color=BLUE)
ch.points([50, km_equal], [38.01, 38.01], color=INK, r=4.5)
ch.plot([50, km_equal], [38.01, 38.01], color=MUTED, sw=1, dash="2,3")
ch.label(470, 62, "black dots: 50 km of cable and ≈ 830 km of 110 kV overhead line both produce 38 Mvar",
         size=10, color=MUTED, anchor="middle")
ch.legend(x=ch.X(20), y=ch.Y(670))
ch.save(HERE / "07_charging.svg")

# ---- Figure 7.4: the Ferranti effect -----------------------------------------------------------------------------
Lf = np.linspace(0, 650, 27)
pa = Chart(440, 340, (0, 650), (0.98, 1.32), "line length (km)", "V_r / V_s with the far end open",
           xticks=range(0, 601, 200), yticks=[1.0, 1.05, 1.1, 1.15, 1.2, 1.25, 1.3], yfmt="{:.2f}",
           margin=(62, 16, 34, 46))
pa.plot(Lf, [abs(1 / abcd_exact(l)[0, 0]) if l > 0 else 1.0 for l in Lf], color=BLUE, sw=2.2,
        label="exact distributed line")
pa.plot(Lf, [abs(1 / abcd_pi(*nominal_pi(l))[0, 0]) for l in Lf], color=RED, sw=1.8, dash="5,3",
        label="one π section")
pa.points(list(pp_ferr), [pp_ferr[l][0] for l in pp_ferr], color=INK, r=4.5, label="pandapower (one π section)")
for l in pp_ferr:
    pa.label(l, pp_ferr[l][0], f"{400 * pp_ferr[l][0]:.0f} kV", dx=-8, dy=-6, size=10, anchor="end")
pa.text(pa.ml, 20, "A: the open-end voltage rises with length", size=12, weight="bold")
pa.legend(x=pa.X(20), y=pa.Y(1.29))
# panel B: phasors of the unloaded 600 km pi section, receiving voltage as reference
Z6, Y6 = nominal_pi(600)
Vr = 400 / abcd_pi(Z6, Y6)[0, 0]                           # kV, with V_s = 400 kV at some angle
Vr_ref = abs(Vr) + 0j
I6 = Y6 / 2 * Vr_ref                                      # charging current of the receiving half-shunt (kA)
dV = Z6 * I6
Vs6 = Vr_ref + dV
assert np.isclose(abs(Vs6), 400.0) and round(abs(Vr_ref), 2) == 502.08
pb = Canvas(320, 340, "")
cx, cy, s = 30, 200, 0.5
pb.line(cx - 10, cy, cx + 290, cy, stroke="#bbbbbb", sw=1)
pb.line(cx + Vr_ref.real * s, cy, cx + Vs6.real * s, cy - Vs6.imag * s, stroke=RED, sw=2.6, arrow=True)
pb.line(cx, cy, cx + Vr_ref.real * s, cy, stroke=BLUE, sw=2.6, arrow=True)
pb.line(cx, cy, cx + Vs6.real * s, cy - Vs6.imag * s, stroke=GREEN, sw=2.6, arrow=True)
pb.line(cx + Vr_ref.real * s - 2, cy, cx + Vr_ref.real * s - 2, cy - 70, stroke=PURPLE, sw=2.2, arrow=True)
pb.text(cx + Vr_ref.real * s - 8, cy - 74, "I (leads by 90°)", size=10, color=PURPLE, anchor="end")
pb.text(cx + 120, cy + 18, f"V_r = {abs(Vr_ref):.0f} kV", size=11, color=BLUE, anchor="middle", weight="bold")
pb.text(cx + 100, cy - 14, f"V_s = {abs(Vs6):.0f} kV", size=11, color=GREEN, anchor="middle", weight="bold")
pb.text(cx + Vr_ref.real * s - 20, cy + 34, f"Z · I = {abs(dV):.0f} kV,", size=10, color=RED, anchor="middle")
pb.text(cx + Vr_ref.real * s - 20, cy + 48, "pointing backwards", size=10, color=RED, anchor="middle")
pb.text(160, 20, "B: phasors, 600 km, far end open", size=12, anchor="middle", weight="bold")
pb.text(160, 290, "the leading charging current through the", size=10, anchor="middle", color=MUTED)
pb.text(160, 304, "inductance makes V_s shorter than V_r:", size=10, anchor="middle", color=MUTED)
pb.text(160, 318, "seen from the source, the voltage rises", size=10, anchor="middle", color=MUTED)
combine([(pa, 0, 0), (pb, 440, 0)], 760, 340, "Figure 7.4: the Ferranti effect").save(HERE / "07_ferranti.svg")

# ---- Figure 7.5: surge impedance loading -------------------------------------------------------------------------
pa = Chart(380, 330, (0, 900), (0.8, 1.08), "load at the far end (MW)", "receiving voltage (pu)",
           xticks=range(0, 901, 300), yticks=[0.8, 0.85, 0.9, 0.95, 1.0, 1.05], yfmt="{:.2f}", margin=(60, 16, 34, 46))
pa.plot(sil_loads, sil_curve[:, 0], color=BLUE, sw=2.2)
pa.points(list(table), [table[P][0] for P in table], color=INK, r=4)
pa.plot([SIL, SIL], [0.8, 1.08], color=RED, sw=1.4, dash="5,3")
pa.plot([0, 900], [1, 1], color=MUTED, sw=1)
pa.label(SIL, 0.8, f"SIL ≈ {SIL:.0f} MW", dx=-4, dy=-8, size=10, color=RED, anchor="end")
pa.label(900, table[900][0], f"{table[900][0]:.3f}", dx=-6, dy=4, size=10, anchor="end")
pa.label(200, table[200][0], f"{table[200][0]:.3f}", dx=4, dy=-8, size=10)
pa.text(pa.ml, 20, "A: voltage at the far end", size=12, weight="bold")
pb = Chart(380, 330, (0, 900), (-250, 550), "load at the far end (MW)", "reactive power from the source (Mvar)",
           xticks=range(0, 901, 300), yticks=range(-200, 501, 100), margin=(64, 16, 34, 46))
pb.plot(sil_loads, sil_curve[:, 1], color=GREEN, sw=2.2)
pb.points(list(table), [table[P][1] for P in table], color=INK, r=4)
pb.plot([SIL, SIL], [-250, 550], color=RED, sw=1.4, dash="5,3")
pb.plot([0, 900], [0, 0], color=MUTED, sw=1)
pb.label(30, 470, "left of the red line (below SIL):", size=10, color=MUTED)
pb.label(30, 470, "the line produces Q", dy=14, size=10, color=MUTED)
pb.label(30, 340, "right of it (above SIL):", size=10, color=MUTED)
pb.label(30, 340, "the line consumes Q", dy=14, size=10, color=MUTED)
pb.label(200, table[200][1], f"{table[200][1]:.0f}".replace("-", "−"), dx=4, dy=16, size=10)
pb.label(900, table[900][1], f"{table[900][1]:.0f}", dx=-6, dy=4, size=10, anchor="end")
pb.text(pb.ml, 20, "B: reactive power the source supplies", size=12, weight="bold")
combine([(pa, 0, 0), (pb, 380, 0)], 760, 330,
        "Figure 7.5: a lossless 300 km, 400 kV line at unity power factor loads").save(HERE / "07_sil.svg")

# ---- Figure 7.6: accuracy of a chain of pi sections ----------------------------------------------------------------
Ns = [1, 2, 5, 10, 20, 50, 100]
ch = Chart(620, 340, (-0.1, 2.1), (-8.5, 0.5), "number of π sections (log scale)", "error of V_r / V_s (%, log scale)",
           "Figure 7.6: a chain of π sections converges to the exact line", xticks=[], yticks=[],
           margin=(70, 20, 20, 48))
for n in Ns:
    ch.line(ch.X(np.log10(n)), ch.mt, ch.X(np.log10(n)), ch.h - ch.mb, stroke="#e3e3e3", sw=1)
    ch.text(ch.X(np.log10(n)), ch.h - ch.mb + 16, str(n), size=11, anchor="middle", color=MUTED)
for e in range(-8, 1, 2):
    ch.line(ch.ml, ch.Y(e), ch.w - ch.mr, ch.Y(e), stroke="#e3e3e3", sw=1)
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    ch.text(ch.ml - 6, ch.Y(e) + 4, f"10{sup}", size=11, anchor="end", color=MUTED)
for length, col in ((600, RED), (300, BLUE), (100, GREEN)):
    ex = ferr_exact[length]
    errs = [100 * (abs(1 / abcd_chain(length, n)[0, 0]) - ex) / ex for n in Ns]
    assert all(e > 0 for e in errs) and np.allclose(errs[0], err1[length])
    ch.plot(np.log10(Ns), np.log10(errs), color=col, sw=2.2, label=f"{length} km")
    ch.points(np.log10(Ns), np.log10(errs), color=col, r=3.5)
    ch.label(0, np.log10(errs[0]), f"{errs[0]:.5f} %", dx=8, dy=-6, size=10, color=col)
ch.label(0.03, -7.7, "10 times more sections → 100 times smaller error", size=10, color=MUTED)
ch.legend(x=ch.X(1.45), y=ch.Y(0.2))
ch.save(HERE / "07_sections.svg")

print("EE-3.2 figures written and checked")
