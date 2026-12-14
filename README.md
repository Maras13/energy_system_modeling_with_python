# Energy System Modelling with Python

A 24-week, project-based course that takes you from Python and energy data to research-level models of
the power system. The case study throughout is **Croatia and its neighbours** (Slovenia, Hungary, Bosnia
and Herzegovina, Serbia; Italy and Austria as price references). The backbone is **PyPSA**: one model that
grows from a single bus to a meshed, multi-period expansion model, opened up and rebuilt by hand along the way.

**About 950 hours · 24 weeks at 40 h/week · six portfolio projects · two assessments**

## Who it is for

You write Python comfortably (pandas, Git, APIs) but have no electrical engineering background, and the
maths you once learnt is rusty. The course builds circuits and power from first principles and refreshes
each piece of maths just before it is needed.

## Course map

| Weeks | Module | What you build | Project |
|---|---|---|---|
| 1–9 (parallel) | [00 · Foundations](00_foundations/) | Circuits, AC power, three-phase, lines, transformers; LP duality and KKT | — |
| 1–3 | [01 · Python for energy modelling](01_python_for_energy_modelling/) | ENTSO-E data, weather to power, your first PyPSA network, a reproducible project | [P1](01_python_for_energy_modelling/PROJECT_P1.md) |
| 4–5 | [02 · Electricity markets](02_electricity_markets/) | Market clearing, price formation, European market coupling | [P2](02_electricity_markets/PROJECT_P2.md) |
| 6–9 | [03 · Linear programming](03_linear_programming/) | Dispatch LPs in Linopy, PyPSA's model, unit commitment, hydro, rolling horizon | [P3](03_linear_programming/PROJECT_P3.md) |
| 10–11 | [06 · Energy forecasting](06_energy_forecasting/) | Load, renewable and price forecasts, and what their errors cost | — |
| 11 | [Assessment 1](assessments/) | Weeks 1–11 | — |
| 12–15 | [04 · Power flow analysis](04_power_flow_analysis/) | Your own AC power flow, nodal prices, market coupling, N-1, voltage, frequency | [P4](04_power_flow_analysis/PROJECT_P4.md) |
| 16–18 | [05 · System expansion](05_system_expansions/) | Investment and capacity expansion with storage, grids, CO₂ targets, scenarios | [P5](05_system_expansions/PROJECT_P5.md) |
| 19 | [Assessment 2](assessments/) and [project management](08_final_project/01_project_management.ipynb) | Weeks 12–18; how to run an optimisation study; the final-project proposal | — |
| new | [09 · Demand-side energy optimisation](09_demand_side_optimisation/) | Thermodynamics, audits, buildings, industry, on-site PV and storage, data centres, investment, ISO 50001 | — |
| 20–21 | [07 · Advanced optimization](07_advanced_optimization/) | Stochastic and robust planning, Pareto fronts, Benders, security constraints | — |
| 22–24 | [08 · Final project](08_final_project/) | One question about Croatia answered with the whole chain | [P6](08_final_project/PROJECT_P6.md) |

The forecasting module is numbered 06 but comes after Module 03 in the schedule. Module 09 is being written; when it is complete it takes weeks 19–22, and everything after week 18 moves back by four weeks (a 28-week course). The full plan, with
competence levels and checkpoints, is in [`COURSE_PLAN.md`](COURSE_PLAN.md).

## How each lesson works

1. Read and run the **lecture notebook** in the module folder.
2. Do the **exercise** with the same name in `exercise/`.
3. Compare with the answer key in `exercise/solutions/`, after you have written your own answers.

Every notebook checks its own results (units, energy balance, a reference value), and every PyPSA result
is reproduced at least once with your own model.

## Setup

Use a fresh environment with Python 3.12:

```bash
conda create -n esm python=3.12 -y
conda activate esm
pip install -r requirements.txt
```

[`requirements.txt`](requirements.txt) is the tested environment for the whole course; it explains why
PyPSA is pinned to 1.2.x.

Some lessons download real data:

- **ENTSO-E:** register on the [Transparency Platform](https://transparency.entsoe.eu), request API access,
  and put your token in a `.env` file at the top of the repo: `ENTSOE_API_KEY=...`. The file is git-ignored.
- **Open-Meteo** weather and **PyPSA technology-data** cost tables need only an internet connection.

Without a token or a connection, the cells that download data skip themselves and the rest of the notebook still runs.

## More

- [`FURTHER_LEARNING.md`](FURTHER_LEARNING.md): Fabian Neumann's *Data Science for Energy System
  Modelling* lectures, mapped video by video to these lessons, and a reading list of papers and books.
- [`LICENSE`](LICENSE): MIT. Third-party data keep their own licences, cited where they are used.
