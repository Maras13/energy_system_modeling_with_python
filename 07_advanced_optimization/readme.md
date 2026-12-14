# 07 · Advanced optimization

The research-level methods the final project needs: planning under uncertainty, several objectives at
once, models too large to solve directly, and grids that must survive any single outage.

**Weeks** 24–25 · **Prerequisites** Module 03 (LP, duality, Linopy), Module 04 (PTDFs, LODFs, N-1) and Module 05 (expansion, scenarios, adequacy) · **Used in** the [final project](../08_final_project/)

## Lessons

| Lesson | What you learn |
|---|---|
| [1 · Stochastic and robust planning](01_stochastic_robust.ipynb) · [exercise](exercise/01_stochastic_robust.ipynb) | Sample average approximation, in- vs. out-of-sample cost, the optimizer's curse, robust counterparts from LP duality, the price of robustness |
| [2 · Multi-objective and MGA](02_multi_objective_mga.ipynb) · [exercise](exercise/02_multi_objective_mga.ipynb) | Cost vs. CO₂ Pareto fronts by ε-constraints and weighted sums, near-optimal alternatives (MGA), checked against PyPSA |
| [3 · Time and space reduction](03_time_space_reduction.ipynb) · [exercise](exercise/03_time_space_reduction.ipynb) | Averaged steps, segments and representative days judged by the plan they produce, merging buses with PyPSA's clustering |
| [4 · Benders decomposition](04_benders_decomposition.ipynb) · [exercise](exercise/04_benders_decomposition.ipynb) | Master and subproblems, optimality cuts from duals, multi-cut Benders, when decomposition pays |
| [5 · Security-constrained planning](05_security_constrained.ipynb) · [exercise](exercise/05_security_constrained.ipynb) | N-1 in expansion planning over a year, why a uniform 70 % rating is neither secure nor efficient, constraint generation |

## Shared code and data

[`optimization_data.py`](optimization_data.py) reuses Module 05's data: technology-data v0.16.0 through
`expansion_data.py` (cached in `05_system_expansions/.cache/`, GPL-3.0, not copied here) and the synthetic
Croatian profiles, whose seeds choose the weather year. It also holds Module 05's two-stage expansion
model (`build()`) and five-bus network (`five_bus_network()`), so each lesson can concentrate on its method.

The reading list for these lessons is in [`FURTHER_LEARNING.md`](../FURTHER_LEARNING.md).

## Setup

`pip install -r requirements.txt` from the repo root ([setup](../README.md#setup)). Answer keys are in
`exercise/solutions/`; open them after you have written your own answers.
