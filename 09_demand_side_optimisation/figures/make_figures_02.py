"""Original figures for lesson 2 (energy audits, baselines and savings).

Every number in a figure is computed here with the lesson's own formulas and data, and checked against the
value the lesson prints. Run from anywhere: python 09_demand_side_optimisation/figures/make_figures_02.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "tools")]
from site_data import MEASURE_DATE, SCHOOL, school_meters  # noqa: E402
from svgfig import MUTED, PALETTE, Canvas, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE
meters = school_meters()


# ---- the lesson's calculations ------------------------------------------------------------------------
def degree_days(hourly_temperature):
    daily = hourly_temperature.resample("D").mean()
    return (18 - daily).where(daily <= 15, 0)


def cooling_degree_days(hourly_temperature):
    daily = hourly_temperature.resample("D").mean()
    return (daily - 21).where(daily >= 24, 0)


def fit_statistics(measured, predicted, n_parameters):
    n, residual = len(measured), measured - predicted
    r2 = 1 - (residual ** 2).sum() / ((measured - measured.mean()) ** 2).sum()
    cv_rmse = np.sqrt((residual ** 2).sum() / (n - n_parameters)) / measured.mean()
    nmbe = residual.sum() / ((n - n_parameters) * measured.mean())
    return r2, cv_rmse, nmbe


before = meters[meters.index < MEASURE_DATE]
profile = before.groupby([before["school day"], before.index.hour])["electricity (kW)"].mean().unstack(0)
night = before[(before.index.hour >= 1) & (before.index.hour <= 4)]["electricity (kW)"]
base_load = night.median()
assert round(base_load, 1) == 18.0 and round(base_load * 8760 / 1000) == 157

monthly = pd.DataFrame({"gas (kWh)": meters["gas (kWh)"].resample("MS").sum(),
                        "HDD": degree_days(meters["temperature (deg C)"]).resample("MS").sum()})
base_m = monthly[monthly.index.year <= 2024]
X = np.column_stack([np.ones(len(base_m)), base_m["HDD"]])
(a, b), *_ = np.linalg.lstsq(X, base_m["gas (kWh)"].to_numpy(), rcond=None)
r2, cv, nmbe = fit_statistics(base_m["gas (kWh)"].to_numpy(), a + b * base_m["HDD"].to_numpy(), 2)
assert round(a) == 3162 and round(b, 1) == 210.6 and round(r2, 3) == 0.993 and round(cv, 3) == 0.078
m25 = monthly[monthly.index.year == 2025]
assert round(m25["gas (kWh)"].sum() / 1000, 1) == 529.1 and round((a + b * m25["HDD"]).sum() / 1000, 1) == 527.1

gas_year = monthly["gas (kWh)"].groupby(monthly.index.year).sum()
hdd = monthly["HDD"].groupby(monthly.index.year).sum()
el_year = meters["electricity (kW)"].groupby(meters.index.year).sum()
enpi = pd.DataFrame({"gas per m2": gas_year / SCHOOL["floor area (m2)"],
                     "heating gas per degree day": (gas_year - 12 * a) / hdd,
                     "electricity per pupil": el_year / SCHOOL["pupils"],
                     "degree days": hdd})
assert [round(v, 1) for v in enpi["gas per m2"]] == [95.5, 97.6, 105.8]
assert [round(v, 1) for v in enpi["heating gas per degree day"]] == [211.1, 210.2, 211.5]
assert [round(v, 1) for v in enpi["electricity per pupil"]] == [390.8, 389.0, 283.8]

daily = pd.DataFrame({"electricity (kWh)": meters["electricity (kW)"].resample("D").sum(),
                      "school day": meters["school day"].resample("D").max().astype(float),
                      "CDD": cooling_degree_days(meters["temperature (deg C)"])})
base_d = daily[daily.index < "2025-01-01"]
Xd = np.column_stack([np.ones(len(base_d)), base_d["school day"], base_d["CDD"]])
coef, *_ = np.linalg.lstsq(Xd, base_d["electricity (kWh)"].to_numpy(), rcond=None)
model_all = np.column_stack([np.ones(len(daily)), daily["school day"], daily["CDD"]]) @ coef
daily["model (kWh)"] = model_all
report = daily[daily.index >= MEASURE_DATE]
savings = (report["model (kWh)"] - report["electricity (kWh)"]).sum()
assert round(savings / 1000, 1) == 63.6


# ---- Figure 2.1: the plan-do-check-act cycle of an energy management system ---------------------------
c = Canvas(720, 380, "Figure 2.1: the plan-do-check-act cycle of ISO 50001")
cx, cy = 360, 200
c.items.append(f'<circle cx="{cx}" cy="{cy}" r="95" fill="none" stroke="#c9d6e3" stroke-width="10"/>')
for a1, a2 in [(-62, -25), (25, 55), (118, 155), (205, 242)]:            # arrows along the ring, clockwise
    p1 = (cx + 95 * np.cos(np.radians(a1)), cy + 95 * np.sin(np.radians(a1)))
    p2 = (cx + 95 * np.cos(np.radians(a2)), cy + 95 * np.sin(np.radians(a2)))
    c.line(*p1, *p2, stroke=GREY, sw=2, arrow=True)
c.text(cx, cy - 6, "energy management", size=13, anchor="middle", weight="bold")
c.text(cx, cy + 12, "system (ISO 50001)", size=13, anchor="middle", weight="bold")
c.text(cx, cy + 32, "continual improvement", size=11, anchor="middle", color=MUTED)
boxes = [
    (250, 14, "PLAN", ["energy review (an audit feeds it)", "energy baseline", "EnPIs, objectives, targets",
                       "action plans"], "#e3effb"),
    (488, 150, "DO", ["install the measures", "operate and maintain", "train people, buy efficiently"], "#e6f4f1"),
    (250, 286, "CHECK", ["measure against the baseline", "verify savings (IPMVP, ISO 50015)",
                         "internal audit"], "#fdf1de"),
    (12, 150, "ACT", ["management review", "correct what went wrong", "set new targets"], "#fde3e3"),
]
for x, y, head, lines, fill in boxes:
    w, h = 220, 22 + 16 * len(lines)
    c.rect(x, y, w, h, fill=fill)
    c.text(x + 10, y + 17, head, size=13, weight="bold")
    for i, s in enumerate(lines):
        c.text(x + 10, y + 34 + 16 * i, "· " + s, size=11)
c.text(12, 372, "Based on the PDCA structure of ISO 50001 and the lesson's text. Schematic, not a copy of a figure "
       "from the standard.", size=10, color=MUTED)
c.save(HERE / "02_pdca_cycle.svg")


# ---- Figure 2.2: average day of the school's electricity, before the measure --------------------------
hours = np.arange(24)
school = profile[True].reindex(hours).to_numpy()
free = profile[False].reindex(hours).to_numpy()
ch = Chart(640, 330, (0, 23), (0, 75), "hour of the day", "mean electricity use (kW)",
           "Figure 2.2: the school's average day before the measure", xticks=range(0, 24, 3))
x7, x16 = ch.X(7), ch.X(16)
ch.items.insert(1, f'<rect x="{x7:.1f}" y="{ch.mt}" width="{x16 - x7:.1f}" height="{ch.h - ch.mt - ch.mb}" '
                   f'fill="#f2f6fa"/>')
ch.text((x7 + x16) / 2, ch.mt + 14, "lesson hours (7:00–16:00)", size=11, anchor="middle", color=MUTED)
ch.plot(hours, school, color=BLUE, label="school day")
ch.plot(hours, free, color=GREEN, label="weekend or holiday")
ch.plot([0, 23], [base_load, base_load], color=RED, sw=1.4, dash="5,4",
        label=f"base load (median, 1–4 am) = {base_load:.1f} kW")
ch.label(16.4, 42, f"{base_load:.0f} kW × 8,760 h", size=11)
ch.label(16.4, 36, f"= {base_load * 8760 / 1000:.0f} MWh a year", size=11)
ch.label(16.4, 30, "(two thirds of the total)", size=11, color=MUTED)
ch.legend(x=ch.ml + 12, y=ch.mt + 40)
ch.save(HERE / "02_load_profile.svg")


# ---- Figure 2.3: the gas baseline: monthly gas use against heating degree days -------------------------
ch = Chart(640, 340, (0, 500), (0, 120), "heating degree days in the month (K·day)", "gas use in the month (MWh)",
           "Figure 2.3: weather baseline for the school's gas")
ch.plot([0, 500], [a / 1000, (a + b * 500) / 1000], color=GREY, sw=1.6,
        label=f"baseline (fitted on 2023–2024): gas = {a:,.0f} kWh + {b:.1f} kWh × HDD")
ch.points(base_m["HDD"], base_m["gas (kWh)"] / 1000, color=BLUE, r=3.6, label="months of 2023 and 2024 (fitted)")
ch.points(m25["HDD"], m25["gas (kWh)"] / 1000, color=RED, r=3.6, label="months of 2025 (not used in the fit)")
ch.label(190, 25, f"R² = {r2:.3f}, CV(RMSE) = {cv:.1%}, NMBE = {abs(nmbe):.1%}", size=11, dy=0)
ch.label(190, 17, "2025: measured 529.1 MWh, baseline 527.1 MWh (+0.4 %)", size=11, dy=0)
ch.label(190, 9, "Yardstick (ASHRAE Guideline 14, monthly): CV ≤ 15 %, NMBE ±5 %", size=10, color=MUTED, dy=0)
ch.legend()
ch.save(HERE / "02_gas_baseline.svg")


# ---- Figure 2.4: simple versus weather-normalised indicators -------------------------------------------
idx = enpi / enpi.loc[2023] * 100
series = [("degree days (the weather)", "degree days", GREY),
          ("gas per m² (simple ratio)", "gas per m2", ORANGE),
          ("heating gas per degree day (normalised)", "heating gas per degree day", BLUE),
          ("electricity per pupil", "electricity per pupil", GREEN)]
ch = Chart(640, 340, (2022.5, 2025.5), (0, 170), "", "index (2023 = 100)",
           "Figure 2.4: simple and normalised energy performance indicators", xticks=[2023, 2024, 2025],
           yticks=list(range(0, 161, 20)))
wbar = 0.17
for k, (lab, col_name, colour) in enumerate(series):
    xs = [yr + (k - 1.5) * wbar for yr in (2023, 2024, 2025)]
    ch.bars(xs, idx[col_name].to_list(), wbar * 0.9, color=colour, label=lab)
    for x, v in zip(xs, idx[col_name]):
        ch.text(ch.X(x), ch.Y(v) - 3, f"{v:.0f}", size=9, anchor="middle")
ch.legend(x=ch.ml + 12, y=ch.mt + 4)
ch.save(HERE / "02_enpi_index.svg")


# ---- Figure 2.5: measured savings with IPMVP Option C: adjusted baseline versus the meter ---------------
weekly = daily[["electricity (kWh)", "model (kWh)"]].resample("W-SUN").sum() / 1000
weekly = weekly.iloc[1:-1]                                   # drop the incomplete first and last week
t = (weekly.index - pd.Timestamp("2023-01-01")).days / 365.25 + 2023
tm = (MEASURE_DATE - pd.Timestamp("2023-01-01")).days / 365.25 + 2023
ch = Chart(680, 340, (2023, 2026), (0, 8), "", "electricity per week (MWh)",
           "Figure 2.5: measuring the savings with an adjusted baseline (IPMVP Option C)",
           xticks=[2023, 2024, 2025, 2026],
           xfmt="Jan {:g}", yticks=range(0, 9))
rep = t >= tm
pts_top = [(ch.X(x), ch.Y(y)) for x, y in zip(t[rep], weekly["model (kWh)"][rep])]
pts_bot = [(ch.X(x), ch.Y(y)) for x, y in zip(t[rep][::-1], weekly["electricity (kWh)"][rep][::-1])]
ch.polygon(pts_top + pts_bot, fill="#cfe8e3", stroke="none")
ch.plot(t, weekly["electricity (kWh)"], color=BLUE, sw=1.4, label="metered electricity")
ch.plot(t[rep], weekly["model (kWh)"][rep], color=RED, sw=1.6, dash="5,3",
        label="adjusted baseline: the model fitted on 2023–2024, run with 2025's school days and weather")
ch.bars([], [], 0, color="#cfe8e3", label=f"savings: {savings / 1000:.1f} MWh from 24 Feb to 31 Dec 2025")
X0 = ch.X(tm)
ch.line(X0, ch.mt, X0, ch.h - ch.mb, stroke=GREY, sw=1.2, dash="3,3")
ch.text(X0 - 6, ch.h - ch.mb - 8, "measure installed", size=10, anchor="end", color=MUTED)
ch.text(ch.X(2024), ch.h - ch.mb - 8, "baseline period (model fitted here)", size=10, anchor="middle", color=MUTED)
ch.text(ch.X(2025.6), ch.h - ch.mb - 8, "reporting period", size=10, anchor="middle", color=MUTED)
ch.legend(x=ch.ml + 12, y=ch.mt + 4)
ch.save(HERE / "02_savings_option_c.svg")

print("lesson 2: 5 figures written and checked")
