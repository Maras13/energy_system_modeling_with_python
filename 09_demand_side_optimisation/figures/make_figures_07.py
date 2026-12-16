"""Original figures for lesson 7 (site investment appraisal: payback, NPV and IRR).

Every number in a figure is computed here with the lesson's own functions (cash flows, the factory bill LP and
the knapsack MILP) and checked against the value the lesson prints. Run from anywhere:
python 09_demand_side_optimisation/figures/make_figures_07.py   (five one-year LPs; a few seconds)
"""
import logging
import sys
from itertools import product
from pathlib import Path

import linopy
import numpy as np
import pandas as pd
import xarray as xr
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "tools")]
from site_data import BUSINESS_TARIFF, factory_load  # noqa: E402
from svgfig import INK, MUTED, PALETTE, Canvas, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE
logging.getLogger("linopy").setLevel(logging.WARNING)

# ---- the lesson's functions (copied from 07_investment_appraisal.ipynb) -----------------------------------
factory = factory_load(2024)
R = 0.06


def npv(cash_flows, rate=R):
    return sum(c / (1 + rate) ** t for t, c in enumerate(cash_flows))


def irr(cash_flows, low=-0.9, high=10.0):
    return brentq(lambda rate: npv(cash_flows, rate), low, high)


def payback(cash_flows, rate=0.0):
    flows = [c / (1 + rate) ** t for t, c in enumerate(cash_flows)]
    cumulative = np.cumsum(flows)
    for t in range(1, len(flows)):
        if cumulative[t] >= 0:
            return t - 1 + -cumulative[t - 1] / flows[t]
    return np.inf


def appraise(cash_flows, rate=R):
    out = {"investment (kEUR)": -cash_flows[0] / 1000, "NPV (kEUR)": npv(cash_flows, rate) / 1000,
           "simple payback (yr)": payback(cash_flows), "discounted payback (yr)": payback(cash_flows, rate)}
    try:
        out["IRR"] = irr(cash_flows)
    except ValueError:
        out["IRR"] = np.nan
    out["PI"] = out["NPV (kEUR)"] / out["investment (kEUR)"]
    return out


def yearly_bill(pv_kwp=0.0, battery_kwh=0.0, battery_kw=0.0, peak_charge=BUSINESS_TARIFF["peak charge (EUR/kW per month)"],
                export_price=BUSINESS_TARIFF["export (EUR/kWh)"]):
    hour = pd.RangeIndex(len(factory), name="hour")
    arr = lambda x: xr.DataArray(np.asarray(x, dtype=float), coords=[hour])  # noqa: E731
    month = xr.DataArray(factory.index.month.to_numpy(), coords=[hour], name="month")
    m = linopy.Model()
    imp = m.add_variables(lower=0, coords=[hour], name="import")
    exp = m.add_variables(lower=0, coords=[hour], name="export")
    pv = m.add_variables(lower=0, upper=arr(pv_kwp * factory["solar per kWp"]), coords=[hour], name="pv")
    ch = m.add_variables(lower=0, upper=battery_kw, coords=[hour], name="charge")
    dis = m.add_variables(lower=0, upper=battery_kw, coords=[hour], name="discharge")
    soc = m.add_variables(lower=0, upper=battery_kwh, coords=[hour], name="soc")
    peak = m.add_variables(lower=0, coords=[pd.RangeIndex(1, 13, name="month")], name="peak")
    m.add_constraints(pv + imp + dis - exp - ch == arr(factory["load (kW)"]), name="balance")
    m.add_constraints(soc - soc.roll(hour=1) - 0.95 * ch + dis / 0.95 == 0, name="battery")
    m.add_constraints(imp - peak.sel(month=month) <= 0, name="monthly peak")
    m.add_objective((arr(factory["energy price (EUR/kWh)"]) * imp).sum() - export_price * exp.sum()
                    + peak_charge * peak.sum())
    status, condition = m.solve(solver_name="highs", output_flag=False)
    assert status == "ok", condition
    return m.objective.value


def pv_cash_flows(kwp=500, saving=None, capex_per_kwp=600, degradation=0.005, om_share=0.01,
                  inverter_per_kwp=40, life=25):
    capex = kwp * capex_per_kwp
    flows = [-capex]
    for t in range(1, life + 1):
        flow = saving * (1 - degradation) ** (t - 1) - om_share * capex
        if t == 12:
            flow -= inverter_per_kwp * kwp
        flows.append(flow)
    return flows


base_bill = yearly_bill()
savings = {kwp: base_bill - yearly_bill(kwp) for kwp in [250, 500, 750, 1000]}
assert round(base_bill, 1) == 291767.5 and round(savings[500], 1) == 68244.2
assert [round(savings[k], 3) for k in (250, 750, 1000)] == [37583.922, 95692.737, 118893.188]
SAVING_PV = savings[500]
sizes = pd.DataFrame({k: appraise(pv_cash_flows(k, savings[k])) for k in savings}).T

# ---- Figure 7.1: the example project's cash flows and the two paybacks -------------------------------------
ex = [-100_000] + [12_000] * 15
ex_npv, ex_irr = npv(ex), irr(ex)
spb, dpb = payback(ex), payback(ex, R)
assert (round(ex_npv, 2), round(spb, 3), round(dpb, 3), round(ex_irr, 6)) == (16546.99, 8.333, 11.898, 0.084418)
years = np.arange(16)
cum = np.cumsum(ex) / 1000
cum_d = np.cumsum([c / (1 + R) ** t for t, c in enumerate(ex)]) / 1000
ch = Chart(720, 380, (-0.6, 15.6), (-110, 90), "year", "kEUR (real, today's purchasing power)",
           "Figure 7.1: cash flows of the example project, and the simple and discounted payback",
           xticks=range(0, 16), yticks=range(-100, 91, 20), margin=(66, 196, 20, 46))
for t, c in zip(years, ex):
    v = c / 1000
    ch.bars([t], [abs(v)], 0.6, color=RED if v < 0 else "#9cc3e6", bottom=[min(v, 0)])
ch.bars([], [], 0.6, color="#9cc3e6", label="cash flow in the year")
ch.plot([-0.6, 15.6], [0, 0], color=INK, sw=1)
ch.plot(years, cum, color=BLUE, sw=2.2, label="cumulative cash flow")
ch.points(years, cum, color=BLUE, r=2.5)
ch.plot(years, cum_d, color=GREEN, sw=2.2, dash="6,3", label="cumulative discounted at 6 %")
ch.points(years, cum_d, color=GREEN, r=2.5)
for x, col, s, y_end in [(spb, BLUE, f"payback {spb:.1f} yr", -70), (dpb, GREEN, f"discounted payback {dpb:.1f} yr", 30)]:
    ch.plot([x, x], [0, y_end], color=col, sw=1, dash="3,3")
    ch.label(x, y_end, s, dx=0, dy=14 if y_end < 0 else -6, size=10, color=col, anchor="middle")
ch.label(15, cum_d[-1], f"NPV {ex_npv / 1000:.1f} kEUR", dx=8, dy=4, size=10, color=GREEN)
ch.label(15, cum[-1], f"{cum[-1]:.0f} kEUR undiscounted", dx=8, dy=4, size=10, color=BLUE)
ch.legend(x=ch.w - ch.mr + 14, y=ch.mt + 210)
ch.save(HERE / "07_example_payback.svg")
assert round(cum[-1]) == 80 and abs(cum_d[-1] - ex_npv / 1000) < 1e-9

# ---- Figure 7.2: the NPV profile of the example project, and the IRR ---------------------------------------
rates = np.linspace(0, 0.15, 61)
ch = Chart(640, 340, (0, 15), (-40, 90), "discount rate (%)", "NPV (kEUR)",
           "Figure 7.2: the NPV of the example project at every discount rate; the IRR is where it crosses zero",
           xticks=range(0, 16, 1), yticks=range(-40, 91, 20), margin=(66, 20, 20, 46))
ch.plot([0, 15], [0, 0], color=INK, sw=1)
ch.plot(rates * 100, [npv(ex, r) / 1000 for r in rates], color=BLUE, sw=2.4)
ch.points([6], [ex_npv / 1000], color=GREEN, r=4.5)
ch.label(6, ex_npv / 1000, f"at 6 %: NPV {ex_npv / 1000:.1f} kEUR > 0, so invest", dx=8, dy=-6, size=10, color=GREEN)
ch.points([ex_irr * 100], [0], color=RED, r=4.5)
ch.label(ex_irr * 100, 0, f"IRR {ex_irr:.2%}: NPV = 0", dx=8, dy=-8, size=10, color=RED)
ch.points([0], [npv(ex, 0) / 1000], color=BLUE, r=4)
ch.label(0, npv(ex, 0) / 1000, "at 0 %: the plain sum, 80 kEUR", dx=8, dy=4, size=10, color=BLUE)
ch.save(HERE / "07_npv_profile.svg")
assert abs(npv(ex, 0) - 80_000) < 1e-9

# ---- Figure 7.3: the 500 kWp solar plant over 25 years -----------------------------------------------------
pv_flows = pv_cash_flows(500, SAVING_PV)
a = appraise(pv_flows)
assert (round(a["NPV (kEUR)"], 3), round(a["simple payback (yr)"], 3), round(a["discounted payback (yr)"], 3),
        round(a["IRR"], 3)) == (485.805, 4.643, 5.622, 0.209)
assert round(pv_flows[12] / 1000, 1) == 41.6
t25 = np.arange(26)
cum_d = np.cumsum([c / (1 + R) ** t for t, c in enumerate(pv_flows)]) / 1000
ch = Chart(720, 380, (-0.6, 25.6), (-320, 520), "year", "kEUR (real)",
           "Figure 7.3: the 500 kWp solar plant over 25 years: yearly cash flows and the cumulative discounted value",
           xticks=range(0, 26, 5), yticks=range(-300, 501, 100), margin=(66, 20, 20, 46))
for t, c in zip(t25, pv_flows):
    v = c / 1000
    ch.bars([t], [abs(v)], 0.65, color=RED if v < 0 else ("#e9c46a" if t == 12 else "#9cc3e6"), bottom=[min(v, 0)])
ch.plot([-0.6, 25.6], [0, 0], color=INK, sw=1)
ch.plot(t25, cum_d, color=GREEN, sw=2.4, label="cumulative discounted cash flow (6 %)")
ch.label(0, -250, "investment 300 kEUR", dx=10, dy=4, size=10, color=RED)
ch.label(12, 110, "year 12: new inverters (−20 kEUR)", dx=0, dy=0, size=10, color="#b07d00", anchor="middle")
ch.plot([12, 12], [pv_flows[12] / 1000 + 4, 100], color="#b07d00", sw=1)
ch.plot([a["discounted payback (yr)"]] * 2, [0, -60], color=GREEN, sw=1, dash="3,3")
ch.label(a["discounted payback (yr)"], -60, f"discounted payback {a['discounted payback (yr)']:.1f} yr", dx=6, dy=12,
         size=10, color=GREEN)
ch.label(25, cum_d[-1], f"NPV {a['NPV (kEUR)']:.0f} kEUR", dx=-4, dy=-10, size=11, color=GREEN, anchor="end")
ch.text(ch.ml + 220, ch.mt + 18, f"yearly saving falls 0.5 %/yr (degradation): {pv_flows[1] / 1000:.1f} kEUR in "
        f"year 1, {pv_flows[25] / 1000:.1f} kEUR in year 25", size=10, color=MUTED)
ch.legend(x=ch.ml + 220, y=ch.mt + 40)
ch.save(HERE / "07_pv_cash_flows.svg")

# ---- Figure 7.4: four plant sizes, ranked by NPV and by IRR -------------------------------------------------
c = Canvas(780, 330, "Figure 7.4: four sizes of solar plant: the NPV keeps rising while the IRR falls")
labels = ["250", "500", "750", "1,000"]
left = Chart(390, 300, (0.4, 4.6), (0, 900), "plant size (kWp)", "NPV (kEUR)", xticks=[1, 2, 3, 4], xfmt=" ",
             yticks=range(0, 901, 150), margin=(62, 12, 20, 46))
right = Chart(390, 300, (0.4, 4.6), (0, 30), "plant size (kWp)", "IRR (%)", xticks=[1, 2, 3, 4], xfmt=" ",
              yticks=range(0, 31, 5), margin=(56, 14, 20, 46))
for k, kwp in enumerate([250, 500, 750, 1000], start=1):
    n_, i_ = sizes.loc[kwp, "NPV (kEUR)"], sizes.loc[kwp, "IRR"] * 100
    left.bars([k], [n_], 0.55, color=GREEN)
    left.text(left.X(k), left.Y(n_) - 5, f"{n_:.0f}", size=10, anchor="middle")
    right.bars([k], [i_], 0.55, color=BLUE)
    right.text(right.X(k), right.Y(i_) - 5, f"{i_:.1f} %", size=10, anchor="middle")
    for chx in (left, right):
        chx.text(chx.X(k), chx.h - chx.mb + 16, labels[k - 1], size=11, anchor="middle", color=MUTED)
right.plot([0.4, 4.6], [6, 6], color=RED, sw=1.4, dash="5,3")
right.label(4.6, 28, "dashed line: the 6 % discount rate", dx=-4, dy=0, size=10, color=RED, anchor="end")
assert [round(v, 1) for v in sizes["NPV (kEUR)"]] == [285.2, 485.8, 647.1, 756.6]
assert [round(v, 3) for v in sizes["IRR"]] == [0.233, 0.209, 0.194, 0.178]
c.items.append('<g transform="translate(0,30)">')
c.items += left.items
c.items.append("</g>")
c.items.append('<g transform="translate(390,30)">')
c.items += right.items
c.items.append("</g>")
c.text(20, 22, "NPV: the euros the company gains", size=12, weight="bold")
c.text(410, 22, "IRR: the percentage return", size=12, weight="bold")
c.save(HERE / "07_sizes.svg")

# ---- Figure 7.5: a project with two IRRs ---------------------------------------------------------------------
odd = [-100, 230, -132]
low, high = irr(odd, 0.0, 0.15), irr(odd, 0.15, 0.5)
assert (round(low, 4), round(high, 4)) == (0.1, 0.2)
rr = np.linspace(0, 0.30, 61)
ch = Chart(640, 340, (0, 30), (-2.2, 0.6), "discount rate (%)", "NPV (kEUR)",
           "Figure 7.5: the cash flows -100, +230, -132 kEUR have two IRRs, 10 % and 20 %",
           xticks=range(0, 31, 5), yticks=[-2.0, -1.6, -1.2, -0.8, -0.4, 0, 0.4], yfmt="{:.1f}", margin=(66, 20, 20, 46))
ch.plot([0, 30], [0, 0], color=INK, sw=1)
ch.plot(rr * 100, [npv(odd, r) for r in rr], color=BLUE, sw=2.4)
for x in (low, high):
    ch.points([x * 100], [0], color=RED, r=4.5)
ch.label(10, 0, "IRR 10 %", dx=-6, dy=-8, size=10, color=RED, anchor="end")
ch.label(20, 0, "IRR 20 %", dx=6, dy=-8, size=10, color=RED)
n6 = npv(odd, R)
ch.points([6], [n6], color=GREEN, r=4.5)
ch.label(6, n6, f"at 6 %: NPV {n6:.2f} kEUR < 0, so do not invest", dx=8, dy=14, size=10, color=GREEN)
ch.save(HERE / "07_two_irrs.svg")
assert round(n6, 3) == -0.498                                     # -100 + 230/1.06 - 132/1.06^2

# ---- Figure 7.6: tornado chart of the solar NPV ---------------------------------------------------------------
def pv_npv(capex_per_kwp=600, saving_factor=1.0, rate=R, degradation=0.005, om_share=0.01):
    flows = pv_cash_flows(saving=SAVING_PV * saving_factor, capex_per_kwp=capex_per_kwp,
                          degradation=degradation, om_share=om_share)
    return npv(flows, rate) / 1000


cases = {"electricity prices (−30 % / +30 %)": ({"saving_factor": 0.7}, {"saving_factor": 1.3}),
         "discount rate (4 % / 9 %)": ({"rate": 0.04}, {"rate": 0.09}),
         "investment (480 / 720 €/kWp)": ({"capex_per_kwp": 480}, {"capex_per_kwp": 720}),
         "maintenance (0.5 % / 2 % a year)": ({"om_share": 0.005}, {"om_share": 0.02}),
         "degradation (0.25 % / 1 % a year)": ({"degradation": 0.0025}, {"degradation": 0.01})}
base = pv_npv()
tor = {k: (pv_npv(**lo), pv_npv(**hi)) for k, (lo, hi) in cases.items()}
swings = [abs(h - l) for l, h in tor.values()]
assert swings == sorted(swings, reverse=True)                        # already in tornado order
assert [round(s, 1) for s in swings] == [500.5, 347.0, 135.3, 57.5, 54.7]
c = Canvas(780, 330, "Figure 7.6: tornado chart: the solar NPV when one assumption at a time is set low or high")
x0, x1, v0, v1 = 300, 740, 0, 800
X = lambda v: x0 + (v - v0) / (v1 - v0) * (x1 - x0)                # noqa: E731
for v in range(0, 801, 100):
    c.line(X(v), 40, X(v), 280, stroke="#e3e3e3", sw=1)
    c.text(X(v), 296, f"{v}", size=11, anchor="middle", color=MUTED)
c.text((x0 + x1) / 2, 318, "NPV of the 500 kWp plant (kEUR)", size=12, anchor="middle")
for i, (name, (lo, hi)) in enumerate(tor.items()):
    y = 52 + i * 46
    c.text(x0 - 10, y + 16, name, size=11, anchor="end")
    for v, col, lab in [(lo, "#9cc3e6", "low"), (hi, BLUE, "high")]:
        xa, xb = sorted([X(base), X(v)])
        c.items.append(f'<rect x="{xa:.1f}" y="{y}" width="{xb - xa:.1f}" height="24" fill="{col}"/>')
        c.text(X(v) + (6 if v > base else -6), y + 16, f"{v:.0f} ({lab})", size=10,
               anchor="start" if v > base else "end", color=INK)
c.line(X(base), 40, X(base), 280, stroke=INK, sw=1.6)
c.text(X(base), 34, f"base case {base:.0f} kEUR", size=11, anchor="middle", weight="bold")
c.line(X(0), 40, X(0), 280, stroke=RED, sw=1.4, dash="5,3")
c.text(X(0) + 4, 274, "NPV = 0", size=10, color=RED)
c.save(HERE / "07_tornado.svg")

# ---- Figure 7.7: the IRR ranking against the knapsack MILP -----------------------------------------------------
measures = {"IE4 motor": (1_000, 285, 15), "VSD on process pump": (9_000, 21_950, 15),
            "compressed-air package": (8_000, 31_859 - 2_000, 10), "LED retrofit": (60_000, 15_000, 12),
            "roof insulation": (150_000, 12_000, 30)}
flows_by_measure = {n: [-i] + [s] * life for n, (i, s, life) in measures.items()}
for kwp in [250, 500, 750]:
    flows_by_measure[f"PV {kwp} kWp"] = pv_cash_flows(kwp, savings[kwp])
portfolio = pd.DataFrame({n: appraise(f) for n, f in flows_by_measure.items()}).T
BUDGET = 500_000
names = list(portfolio.index)
invest = portfolio["investment (kEUR)"] * 1000
value = portfolio["NPV (kEUR)"] * 1000
chosen, spent = [], 0.0
for name in portfolio.sort_values("IRR", ascending=False).index:
    pv_taken = any(c_.startswith("PV") for c_ in chosen) and name.startswith("PV")
    if value[name] > 0 and spent + invest[name] <= BUDGET and not pv_taken:
        chosen.append(name)
        spent += invest[name]
m = linopy.Model()
measure = pd.Index(names, name="measure")
x = m.add_variables(binary=True, coords=[measure], name="build")
m.add_constraints((xr.DataArray(invest.to_numpy(), coords=[measure]) * x).sum() <= BUDGET, name="budget")
m.add_constraints(x.sel(measure=[n for n in names if n.startswith("PV")]).sum() <= 1, name="one PV size")
m.add_objective(-(xr.DataArray(value.to_numpy(), coords=[measure]) * x).sum())
m.solve(solver_name="highs", output_flag=False)
best = [n for n in names if m.solution["build"].sel(measure=n) > 0.5]
brute = max((cb for cb in product([0, 1], repeat=len(names))
             if np.dot(cb, invest) <= BUDGET and sum(v for v, n in zip(cb, names) if n.startswith("PV")) <= 1),
            key=lambda cb: np.dot(cb, value))
assert abs(np.dot(brute, value) - value[best].sum()) < 1e-6
assert (round(spent / 1000), round(value[chosen].sum() / 1000)) == (378, 784)
assert (round(invest[best].sum() / 1000), round(value[best].sum() / 1000)) == (468, 1065)

mcol = {"compressed-air package": GREEN, "VSD on process pump": "#8fd0c4", "IE4 motor": PURPLE,
        "PV 250 kWp": "#f4d58d", "PV 750 kWp": ORANGE, "LED retrofit": "#9cc3e6", "roof insulation": GREY}
order = ["IE4 motor", "VSD on process pump", "compressed-air package", "PV 250 kWp", "PV 750 kWp", "LED retrofit",
         "roof insulation"]
c = Canvas(780, 380, "Figure 7.7: the same 500 kEUR budget, two ways of choosing: ranked by IRR and the knapsack MILP")
panels = [("investment (kEUR)", invest, 600, range(0, 601, 100)), ("NPV (kEUR)", value, 1200, range(0, 1201, 200))]
for p_i, (ylab, series, ymax, ticks) in enumerate(panels):
    chp = Chart(300, 330, (0.4, 2.6), (0, ymax), "", ylab, xticks=[1, 2], xfmt=" ", yticks=ticks,
                margin=(62, 10, 20, 46))
    for k, sel in enumerate([chosen, best], start=1):
        bottom = 0.0
        for n in order:
            if n in sel and series[n] / 1000 > 0:
                h = series[n] / 1000
                chp.bars([k], [h], 0.6, color=mcol[n], bottom=[bottom])
                bottom += h
        chp.text(chp.X(k), chp.Y(bottom) - 6, f"{bottom:,.0f}", size=11, anchor="middle", weight="bold")
        chp.text(chp.X(k), chp.h - chp.mb + 16, ["ranked by IRR", "knapsack MILP"][k - 1], size=11, anchor="middle")
    if p_i == 0:
        chp.plot([0.4, 2.6], [500, 500], color=RED, sw=1.4, dash="5,3")
        chp.label(0.45, 500, "budget 500", dx=2, dy=-6, size=10, color=RED)
    c.items.append(f'<g transform="translate({p_i * 300},40)">')
    c.items += chp.items
    c.items.append("</g>")
c.text(20, 26, "Money spent", size=12, weight="bold")
c.text(320, 26, "Value created (NPV at 6 %)", size=12, weight="bold")
for i, n in enumerate(order):
    yy = 80 + i * 22
    c.items.append(f'<rect x="616" y="{yy - 11}" width="14" height="12" fill="{mcol[n]}"/>')
    c.text(636, yy, n, size=11)
c.text(616, 80 + len(order) * 22 + 8, "stacked bars: the measures", size=10, color=MUTED)
c.text(616, 80 + len(order) * 22 + 22, "each method chose", size=10, color=MUTED)
c.save(HERE / "07_portfolio.svg")

print("lesson 7: 7 figures written and checked")
