# 03 · Linear programming

The optimisation engine behind every energy model. You build the same dispatch model several times, each
time more complex: on paper, in Linopy, across 24 hours, inside PyPSA, and finally with unit commitment,
hydro reservoirs, demand response and limited foresight.

**Weeks** 6–9 (6–7 linear programming, 8–9 operations and storage) · **Prerequisites** [Maths-2](../00_foundations/09_maths2_lp_geometry_duality.ipynb) (LP duality), [Maths-3](../00_foundations/10_maths3_lagrangians_kkt.ipynb) (KKT) · **Project** [P3](PROJECT_P3.md) · **Checkpoint** week 9: reproduce PyPSA's objective and prices with your own Linopy model to 10⁻⁶

## Lessons

| Lesson | What you learn |
|---|---|
| 1 · Pen and paper | The two-plant LP on graph paper, taught in [Maths-2](../00_foundations/09_maths2_lp_geometry_duality.ipynb) |
| [2 · LP in Linopy](02_lp_in_linopy.ipynb) · [exercise](exercise/02_lp_in_linopy.ipynb) | The two-plant dispatch in Linopy; the merit order solves the same LP; the price as a shadow price |
| [3 · Multi-period dispatch](03_multi_period_dispatch.ipynb) · [exercise](exercise/03_multi_period_dispatch.ipynb) | 24 hours with ramp limits and a battery; prices that are no plant's marginal cost; your model equals PyPSA to 10⁻⁶ |
| [4 · Inside PyPSA](04_inside_pypsa.ipynb) · [exercise](exercise/04_inside_pypsa.ipynb) | PyPSA's `n.model` mapped to your own model, reading duals, custom constraints, the same LP in Pyomo |
| [5 · Using the model](05_using_the_model.ipynb) · [exercise](exercise/05_using_the_model.ipynb) | A full year as an analysis tool: cost breakdowns, sensitivities, policy scenarios, a one-page brief |
| [6 · Unit commitment](06_unit_commitment.ipynb) · [exercise](exercise/06_unit_commitment.ipynb) | On/off decisions as a MILP: minimum output, start-up costs, the integrality gap, pricing and uplift |
| [7 · Hydro reservoirs](07_hydro_reservoirs.ipynb) · [exercise](exercise/07_hydro_reservoirs.ipynb) | Inflow, level and spillage; the water value as a dual and as a bid; pumped storage |
| [8 · Demand response](08_demand_response.ipynb) · [exercise](exercise/08_demand_response.ipynb) | Price-responsive demand, scarcity pricing and VOLL, load shifting compared with pumped storage |
| [9 · Rolling horizon](09_rolling_horizon.ipynb) · [exercise](exercise/09_rolling_horizon.ipynb) | Day-by-day operation with limited foresight, the end-of-horizon problem, look-ahead vs. a terminal water value |

## Project P3

[`PROJECT_P3.md`](PROJECT_P3.md): a Croatian dispatch model in your own Linopy code and in PyPSA, equal to
10⁻⁶. It closes the week-9 checkpoint.

## Setup

`pip install -r requirements.txt` from the repo root ([setup](../README.md#setup)). Answer keys are in
`exercise/solutions/`; open them after you have written your own answers.
