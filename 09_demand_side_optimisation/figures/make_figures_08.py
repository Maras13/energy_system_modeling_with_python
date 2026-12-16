"""Original figures for lesson 8 (energy management and policy).

Every number in a figure is computed here with the lesson's own code (energy review, idle energy, obligations,
action plan) and checked against the value the lesson prints. Run from anywhere:
python 09_demand_side_optimisation/figures/make_figures_08.py   (a few seconds)
"""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "tools")]
from site_data import compressor_meter, factory_gas, factory_load, house_weather, school_meters  # noqa: E402
from svgfig import INK, MUTED, PALETTE, Canvas, Chart  # noqa: E402

BLUE, RED, GREEN, ORANGE, PURPLE, GREY = PALETTE
TJ_PER_GWH = 3.6

# ---- the lesson's numbers (copied from 08_energy_management_policy.ipynb) ---------------------------------
year = 2024
electricity, gas = factory_load(year), factory_gas(year)
outdoor = house_weather(year)["outdoor temperature (deg C)"].to_numpy()
uses = pd.Series({"steam boiler (gas)": gas["steam boiler (kWh)"].sum() / 1000,
                  "space heating (gas)": gas["space heating (kWh)"].sum() / 1000,
                  "compressed air (electricity)": compressor_meter()["electricity (kW)"].sum() / 1000,
                  "process pump (electricity)": 350.0,
                  "cooling (electricity)": (4.0 * np.clip(outdoor - 18, 0, None)).sum() / 1000})
electric_uses = [u for u in uses.index if "electricity" in u]
uses["machines, lighting, offices (electricity)"] = electricity["load (kW)"].sum() / 1000 - uses[electric_uses].sum()
review = pd.DataFrame({"energy (MWh)": uses}).sort_values("energy (MWh)", ascending=False)
review["share"] = review["energy (MWh)"] / review["energy (MWh)"].sum()
review["cumulative share"] = review["share"].cumsum()
assert [round(v, 3) for v in review["energy (MWh)"]] == [2433.753, 1491.411, 728.181, 478.278, 350.0, 44.815]
potential = pd.Series({"steam boiler (gas)": 0.093 * uses["steam boiler (gas)"], "space heating (gas)": 240.0,
                       "compressed air (electricity)": 245.1, "process pump (electricity)": 350.0 - 181.0,
                       "machines, lighting, offices (electricity)": 115.4, "cooling (electricity)": 0.0})
review["potential (MWh)"] = potential
review["potential share of the use"] = review["potential (MWh)"] / review["energy (MWh)"]
review["SEU"] = (review["share"] >= 0.05) & (review["potential share of the use"] >= 0.05)
assert review["SEU"].sum() == 5 and round(review["potential (MWh)"].sum()) == 996

idle = ~electricity["production"]
idle_hours = idle.mean()
idle_el = electricity.loc[idle, "load (kW)"].sum() / electricity["load (kW)"].sum()
idle_gas = gas.loc[~gas["production"], "steam boiler (kWh)"].sum() / gas["steam boiler (kWh)"].sum()
assert (round(idle_hours, 2), round(idle_el, 2), round(idle_gas, 2)) == (0.56, 0.28, 0.12)

factory_years = {y: (factory_load(y)["load (kW)"].sum()
                     + factory_gas(y)[["steam boiler (kWh)", "space heating (kWh)"]].sum().sum()) / 1e6
                 for y in (2023, 2024, 2025)}
school = school_meters()
school_years = (school[["electricity (kW)", "gas (kWh)"]].groupby(school.index.year).sum().sum(axis=1) / 1e6).to_dict()
assert [round(v, 3) for v in factory_years.values()] == [5.466, 5.526, 5.584]
assert [round(v, 3) for v in school_years.values()] == [0.712, 0.721, 0.699]
sites = {"school (lesson 2)": np.mean(list(school_years.values())),
         "food factory (lessons 4, 7)": np.mean(list(factory_years.values())),
         "data centre (lesson 6)": 7.96,
         "the factory if it grew 5-fold": 5 * np.mean(list(factory_years.values()))}
assert [round(v, 2) for v in sites.values()] == [0.71, 5.53, 7.96, 27.63]

FACTORS = pd.DataFrame({"primary energy factor": [1.614, 1.095], "CO2 (t/MWh)": [0.23481, 0.22020]},
                       index=["electricity", "gas"])
plan = pd.DataFrame({"carrier": ["electricity", "electricity", "electricity", "electricity", "gas"],
                     "final energy (MWh/yr)": [245.1, 168.8, 2.2, 115.4, 240.0],
                     "investment (EUR)": [8_000, 9_000, 1_000, 60_000, 150_000],
                     "saving (EUR/yr)": [29_859, 21_950, 285, 15_000, 12_000],
                     "plan year": [1, 1, 1, 2, 3]},
                    index=["compressed-air package", "VSD on process pump", "IE4 motor", "LED retrofit", "roof insulation"])
plan["primary energy (MWh/yr)"] = plan["final energy (MWh/yr)"] * FACTORS.loc[plan["carrier"], "primary energy factor"].to_numpy()
plan["CO2 (t/yr)"] = plan["final energy (MWh/yr)"] * FACTORS.loc[plan["carrier"], "CO2 (t/MWh)"].to_numpy()
assert [round(v, 1) for v in plan["primary energy (MWh/yr)"]] == [395.6, 272.4, 3.6, 186.3, 262.8]
assert round(plan["CO2 (t/yr)"].sum(), 1) == 177.6 and round(plan["primary energy (MWh/yr)"].sum(), 1) == 1120.6

# ---- Figure 8.1: the ISO 50001 PDCA cycle with this module's tools ------------------------------------------
c = Canvas(760, 470, "Figure 8.1: the plan-do-check-act cycle of an energy management system, with the tools of this module")
cx, cy, r = 380, 245, 120
quads = [("PLAN", BLUE, 135, ["energy policy", "energy review: where the", "energy goes, SEUs (section 2)",
                                "EnPIs and baseline (lesson 2)", "targets, action plan (section 4)"]),
         ("DO", GREEN, 45, ["carry out the action plan", "(lessons 3 to 6)", "train the people who run",
                             "the SEUs; buy efficient", "equipment"]),
         ("CHECK", ORANGE, 315, ["measure EnPIs against", "the baseline (lesson 2)", "check the law is met",
                                "(section 3); internal audit"]),
         ("ACT", RED, 225, ["management review", "correct what went wrong", "set new targets",
                            "(continual improvement)"])]
for name, col, ang, lines in quads:
    a0, a1 = math.radians(ang - 45), math.radians(ang + 45)
    p = [(cx, cy)] + [(cx + r * math.cos(a0 + (a1 - a0) * k / 20), cy - r * math.sin(a0 + (a1 - a0) * k / 20))
                      for k in range(21)]
    c.polygon(p, fill=col, stroke="#ffffff", sw=3)
    am = math.radians(ang)
    c.text(cx + 0.55 * r * math.cos(am), cy - 0.55 * r * math.sin(am) + 5, name, size=15, anchor="middle",
           color="#ffffff", weight="bold")
    tx = cx + (r + 40) * math.cos(am)
    ty = cy - (r + 40) * math.sin(am)
    anchor = "end" if math.cos(am) < 0 else "start"
    y0 = ty - 8 * len(lines) + (12 if math.sin(am) > 0 else 6)
    for i, s in enumerate(lines):
        c.text(tx, y0 + 15 * i, s, size=11, anchor=anchor, color=INK)
c.circle(cx, cy, 34, fill="#ffffff")
c.text(cx, cy - 2, "energy", size=11, anchor="middle", weight="bold")
c.text(cx, cy + 12, "performance", size=11, anchor="middle", weight="bold")
for ang in (180, 90, 0, 270):                                      # arrows show the clockwise order P-D-C-A
    a = math.radians(ang)
    x, y = cx + (r + 12) * math.cos(a), cy - (r + 12) * math.sin(a)
    dx, dy = 14 * math.sin(a), 14 * math.cos(a)
    c.line(x - dx, y - dy, x + dx, y + dy, stroke=INK, sw=2, arrow=True)
c.text(cx, 460, "Plan → Do → Check → Act, then round again: the energy management system of ISO 50001", size=11,
       anchor="middle", color=MUTED)
c.save(HERE / "08_pdca.svg")

# ---- Figure 8.2: the energy review as a Pareto chart --------------------------------------------------------
short = {"steam boiler (gas)": ("steam boiler", "gas"), "machines, lighting, offices (electricity)": ("machines,", "lighting, offices"),
         "space heating (gas)": ("space heating", "gas"), "compressed air (electricity)": ("compressed", "air"),
         "process pump (electricity)": ("process", "pump"), "cooling (electricity)": ("cooling", "")}
n = len(review)
ch = Chart(720, 380, (0.4, n + 0.6), (0, 2800), "", "final energy in 2024 (MWh)",
           "Figure 8.2: the factory's energy review: final energy by use, largest first, and the cumulative share",
           xticks=list(range(1, n + 1)), xfmt=" ", yticks=range(0, 2801, 400), margin=(66, 66, 24, 50))
for k, (name, row) in enumerate(review.iterrows(), start=1):
    col = ORANGE if "gas" in name else BLUE
    ch.bars([k], [row["energy (MWh)"]], 0.6, color=col)
    ch.text(ch.X(k), ch.Y(row["energy (MWh)"]) - 5, f"{row['energy (MWh)']:,.0f}", size=10, anchor="middle")
    ch.text(ch.X(k), ch.h - ch.mb + 16, short[name][0], size=10, anchor="middle")
    ch.text(ch.X(k), ch.h - ch.mb + 29, short[name][1], size=10, anchor="middle")
ys = review["cumulative share"].to_numpy() * 2800
ch.plot(range(1, n + 1), ys, color=PURPLE, sw=2)
ch.points(range(1, n + 1), ys, color=PURPLE, r=3.5)
for k, v in enumerate(review["cumulative share"], start=1):
    ch.label(k, v * 2800, f"{v:.0%}", dx=-6, dy=-8, size=10, color=PURPLE, anchor="end")
for p_ in range(0, 101, 20):                                          # right-hand axis for the cumulative share
    yy = ch.Y(p_ / 100 * 2800)
    ch.line(ch.w - ch.mr, yy, ch.w - ch.mr + 5, yy, stroke=PURPLE, sw=1)
    ch.text(ch.w - ch.mr + 8, yy + 4, f"{p_} %", size=10, color=PURPLE)
ch.line(ch.w - ch.mr, ch.mt, ch.w - ch.mr, ch.h - ch.mb, stroke=PURPLE, sw=1)
ch.items.append(f'<rect x="{ch.ml + 330}" y="{ch.mt + 175}" width="14" height="11" fill="{ORANGE}"/>')
ch.text(ch.ml + 350, ch.mt + 185, "gas", size=11)
ch.items.append(f'<rect x="{ch.ml + 330}" y="{ch.mt + 193}" width="14" height="11" fill="{BLUE}"/>')
ch.text(ch.ml + 350, ch.mt + 203, "electricity", size=11)
ch.line(ch.ml + 326, ch.mt + 215, ch.ml + 344, ch.mt + 215, stroke=PURPLE, sw=2)
ch.text(ch.ml + 350, ch.mt + 219, "cumulative share (right axis)", size=11)
ch.text(ch.ml + 330, ch.mt + 240, f"total {review['energy (MWh)'].sum():,.0f} MWh = "
        f"{review['energy (MWh)'].sum() / 1000 * TJ_PER_GWH:.1f} TJ", size=11, color=MUTED)
ch.save(HERE / "08_energy_review.svg")
assert round(review["energy (MWh)"].sum()) == 5526

# ---- Figure 8.3: which uses are significant? ----------------------------------------------------------------
ch = Chart(680, 400, (0, 50), (0, 60), "share of the factory's final energy (%)", "known saving potential (% of the use)",
           "Figure 8.3: significant energy uses: a large share of the energy and a real potential to save",
           xticks=range(0, 51, 10), yticks=range(0, 61, 10), margin=(66, 20, 20, 50))
ch.items.insert(1, f'<rect x="{ch.X(5):.1f}" y="{ch.Y(60):.1f}" width="{ch.X(50) - ch.X(5):.1f}" '
                   f'height="{ch.Y(5) - ch.Y(60):.1f}" fill="#e6f4f1"/>')
ch.plot([5, 5], [0, 60], color=GREEN, sw=1.4, dash="5,3")
ch.plot([0, 50], [5, 5], color=GREEN, sw=1.4, dash="5,3")
ch.text(ch.X(49), ch.Y(57), "significant energy uses (SEU): both at least 5 %", size=11, anchor="end", color=GREEN,
        weight="bold")
offsets = {"steam boiler (gas)": (-8, -22, "end"), "machines, lighting, offices (electricity)": (0, -20, "middle"),
           "space heating (gas)": (8, 4, "start"), "compressed air (electricity)": (8, 4, "start"),
           "process pump (electricity)": (8, 26, "start"), "cooling (electricity)": (8, -6, "start")}
for name, row in review.iterrows():
    x, y = row["share"] * 100, row["potential share of the use"] * 100
    rad = 4 + 18 * math.sqrt(row["potential (MWh)"] / 250)          # circle area grows with the MWh saved
    ch.circle(ch.X(x), ch.Y(y), rad, fill=(ORANGE if "gas" in name else BLUE) if row["SEU"] else GREY)
    dx, dy, anc = offsets[name]
    lab = name.replace(" (gas)", "").replace(" (electricity)", "")
    ch.label(x, y, f"{lab}: {row['potential (MWh)']:,.0f} MWh/yr", dx=dx + (rad if dx > 0 else -rad if dx < 0 else 0),
             dy=dy - (rad if dy < -10 else 0), size=10, anchor=anc)
ch.text(ch.X(49), ch.Y(52), "circle area: MWh a year that could be saved", size=10, anchor="end", color=MUTED)
ch.save(HERE / "08_seu.svg")

# ---- Figure 8.4: energy used when the factory is not producing --------------------------------------------------
ch = Chart(640, 300, (0, 100), (0.4, 3.6), "share (%)", "", "Figure 8.4: energy the factory uses when it is not producing",
           xticks=range(0, 101, 20), yticks=[], margin=(190, 30, 20, 46))
rows = [("hours of the year", idle_hours), ("electricity", idle_el), ("steam-boiler gas", idle_gas)]
for k, (lab, idl) in enumerate(rows[::-1], start=1):
    y0, y1 = ch.Y(k + 0.3), ch.Y(k - 0.3)
    xa, xb, xc = ch.X(0), ch.X((1 - idl) * 100), ch.X(100)
    ch.items.append(f'<rect x="{xa:.1f}" y="{y0:.1f}" width="{xb - xa:.1f}" height="{y1 - y0:.1f}" fill="{BLUE}"/>')
    ch.items.append(f'<rect x="{xb:.1f}" y="{y0:.1f}" width="{xc - xb:.1f}" height="{y1 - y0:.1f}" fill="{RED}"/>')
    ch.text(ch.ml - 10, (y0 + y1) / 2 + 4, lab, size=12, anchor="end")
    ch.text((xa + xb) / 2, (y0 + y1) / 2 + 4, f"producing {1 - idl:.0%}", size=11, anchor="middle", color="#ffffff")
    ch.text((xb + xc) / 2, (y0 + y1) / 2 + 4, f"{idl:.0%}", size=11, anchor="middle", color="#ffffff", weight="bold")
ch.text(ch.X(100), ch.mt - 6, "red: hours without production, and the energy used in them", size=10, anchor="end",
        color=RED)
ch.save(HERE / "08_idle_energy.svg")

# ---- Figure 8.5: which rules apply? (log scale of yearly final energy) --------------------------------------------
c = Canvas(780, 300, "Figure 8.5: which obligations apply to the module's sites, by average yearly final energy")
x0, x1, lo, hi = 60, 740, 0.1, 100.0
X = lambda g: x0 + (math.log10(g) - math.log10(lo)) / (math.log10(hi) - math.log10(lo)) * (x1 - x0)  # noqa: E731
yb = 210
zones = [(lo, 10 / TJ_PER_GWH, "#f2f2f2", "no audit or EnMS duty"),
         (10 / TJ_PER_GWH, 85 / TJ_PER_GWH, "#fdf1de", "energy audit every 4 years + action plan (or an EnMS)"),
         (85 / TJ_PER_GWH, hi, "#e6f4f1", "certified energy management system (ISO 50001)")]
for a, b, col, lab in zones:
    c.items.append(f'<rect x="{X(a):.1f}" y="{yb - 140}" width="{X(b) - X(a):.1f}" height="140" fill="{col}"/>')
c.text((X(lo) + X(10 / TJ_PER_GWH)) / 2, yb - 122, zones[0][3], size=11, anchor="middle", color=MUTED)
c.text((X(10 / TJ_PER_GWH) + X(85 / TJ_PER_GWH)) / 2, yb - 122, "energy audit every 4 years", size=11, anchor="middle",
       color="#b07d00", weight="bold")
c.text((X(10 / TJ_PER_GWH) + X(85 / TJ_PER_GWH)) / 2, yb - 108, "+ action plan (or an EnMS)", size=11, anchor="middle",
       color="#b07d00")
c.text((X(85 / TJ_PER_GWH) + X(hi)) / 2, yb - 122, "certified energy", size=11, anchor="middle", color=GREEN, weight="bold")
c.text((X(85 / TJ_PER_GWH) + X(hi)) / 2, yb - 108, "management system", size=11, anchor="middle", color=GREEN, weight="bold")
c.line(x0, yb, x1, yb, stroke=INK, sw=1.4)
for g in (0.1, 0.3, 1, 3, 10, 30, 100):
    c.line(X(g), yb, X(g), yb + 6, stroke=INK, sw=1)
    c.text(X(g), yb + 20, f"{g:g}", size=11, anchor="middle", color=MUTED)
c.text((x0 + x1) / 2, yb + 40, "average yearly final energy over the last three years (GWh, logarithmic scale)",
       size=12, anchor="middle")
for g, tj in ((10 / TJ_PER_GWH, 10), (85 / TJ_PER_GWH, 85)):
    c.line(X(g), yb - 145, X(g), yb + 6, stroke=RED, sw=1.6, dash="5,3")
    c.text(X(g), yb - 150, f"{g:.2f} GWh = {tj} TJ", size=11, anchor="middle", color=RED, weight="bold")
marks = [("school", sites["school (lesson 2)"], 0, "public body: −1.9 %/yr, renovate 3 %/yr"),
         ("factory", sites["food factory (lessons 4, 7)"], 0, ""),
         ("data centre", sites["data centre (lesson 6)"], 1, "1 MW of IT: EU reporting + waste heat"),
         ("factory × 5", sites["the factory if it grew 5-fold"], 0, "")]
for name, g, lvl, note in marks:
    yy = yb - 20 - 22 * lvl
    c.line(X(g), yy + 6, X(g), yb, stroke=INK, sw=1)
    c.circle(X(g), yb, 5, fill=PURPLE)
    if note:                                                       # the note goes just under the name
        c.text(X(g), yy - 13, f"{name} {g:.2f}", size=11, anchor="middle", weight="bold")
        c.text(X(g), yy, note, size=10, anchor="middle", color=PURPLE)
    else:
        c.text(X(g), yy, f"{name} {g:.2f}", size=11, anchor="middle", weight="bold")
c.text(x0, 30, "EED (EU) 2023/1791 Art. 11 thresholds in TJ; the Croatian Energy Efficiency Act (NN 155/2025) uses "
       "the same values in GWh", size=11, color=MUTED)
c.save(HERE / "08_obligations.svg")
assert round(10 / TJ_PER_GWH, 2) == 2.78 and round(85 / TJ_PER_GWH, 2) == 23.61

# ---- Figure 8.6: the action plan in final and primary energy, and progress after year 1 ------------------------------
c = Canvas(780, 360, "Figure 8.6: the factory's action plan: savings per measure in final and primary energy, and progress after year 1")
left = Chart(470, 320, (0.4, 5.6), (0, 450), "", "MWh a year", xticks=[1, 2, 3, 4, 5], xfmt=" ",
             yticks=range(0, 451, 75), margin=(62, 10, 34, 56))
labs = [("compressed-air", "package"), ("VSD on", "process pump"), ("IE4", "motor"), ("LED", "retrofit"),
        ("roof", "insulation")]
for k, (name, row) in enumerate(plan.iterrows(), start=1):
    left.bars([k - 0.18], [row["final energy (MWh/yr)"]], 0.34, color="#9cc3e6" if row["carrier"] == "electricity"
              else "#f4d58d", label=None)
    left.bars([k + 0.18], [row["primary energy (MWh/yr)"]], 0.34, color=BLUE if row["carrier"] == "electricity"
              else ORANGE)
    left.text(left.X(k + 0.18), left.Y(row["primary energy (MWh/yr)"]) - 4, f"{row['primary energy (MWh/yr)']:.0f}",
              size=9, anchor="middle")
    left.text(left.X(k - 0.18), left.Y(row["final energy (MWh/yr)"]) - 4, f"{row['final energy (MWh/yr)']:.0f}",
              size=9, anchor="middle", color=MUTED)
    left.text(left.X(k), left.h - left.mb + 15, labs[k - 1][0], size=10, anchor="middle")
    left.text(left.X(k), left.h - left.mb + 28, labs[k - 1][1], size=10, anchor="middle")
    left.text(left.X(k), left.h - left.mb + 43, f"year {row['plan year']}", size=10, anchor="middle", color=MUTED)
left.text(left.ml + 6, left.mt - 18, "light: final energy; dark: primary energy (electricity × 1.614, gas × 1.095)",
          size=10, color=MUTED)
done = plan["plan year"] <= 1
prog = [("measures", done.mean()),
        ("final energy saved", plan.loc[done, "final energy (MWh/yr)"].sum() / plan["final energy (MWh/yr)"].sum()),
        ("investment", plan.loc[done, "investment (EUR)"].sum() / plan["investment (EUR)"].sum())]
assert [round(v, 2) for _, v in prog] == [0.6, 0.54, 0.08]
right = Chart(310, 320, (0, 100), (0.4, 3.6), "% of the plan done after year 1", "", xticks=range(0, 101, 25),
              yticks=[], margin=(110, 20, 34, 56))
for k, (lab, v) in enumerate(prog[::-1], start=1):
    y0, y1 = right.Y(k + 0.28), right.Y(k - 0.28)
    right.items.append(f'<rect x="{right.X(0):.1f}" y="{y0:.1f}" width="{right.X(100) - right.X(0):.1f}" '
                       f'height="{y1 - y0:.1f}" fill="#eeeeee"/>')
    right.items.append(f'<rect x="{right.X(0):.1f}" y="{y0:.1f}" width="{right.X(v * 100) - right.X(0):.1f}" '
                       f'height="{y1 - y0:.1f}" fill="{GREEN}"/>')
    right.text(right.ml - 8, (y0 + y1) / 2 + 4, lab, size=11, anchor="end")
    right.text(right.X(v * 100) + 4, (y0 + y1) / 2 + 4, f"{v:.0%}", size=11, weight="bold")
c.items.append('<g transform="translate(0,30)">')
c.items += left.items
c.items.append("</g>")
c.items.append('<g transform="translate(470,30)">')
c.items += right.items
c.items.append("</g>")
c.text(20, 22, "Savings per measure", size=12, weight="bold")
c.text(490, 22, "Progress after year 1 (three measures done)", size=12, weight="bold")
c.save(HERE / "08_action_plan.svg")

print("lesson 8: 6 figures written and checked")
