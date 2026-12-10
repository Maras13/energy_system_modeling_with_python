# 07 · Advanced optimization

## How to use this module

Weeks 20–21 of the course plan: the level-3 methods that the final project (P6) needs. Prerequisites:
Module 03 (LP, duality, Linopy), Module 04 (PTDFs, LODFs, N-1) and Module 05 (the expansion model, scenarios
and adequacy). Setup: `pip install -r requirements.txt` from the repo root.

`optimization_data.py` reuses Module 05's data: technology-data v0.16.0 through `expansion_data.py`
(downloaded once and cached in `05_system_expansions/.cache/`; GPL-3.0, not copied into this MIT-licensed
repository) and the synthetic Croatian demand, solar and wind profiles, whose seeds choose the weather year.
It also holds Module 05 lesson 6's two-stage expansion model as `build()`, checked there against PyPSA, so
that each lesson here can concentrate on its method.

| Lesson | Topic | Status |
|---|---|---|
| `01_stochastic_robust` | Futures as samples: the sample average approximation, in-sample against out-of-sample cost, the optimizer's curse (exact, as a wait-and-see bound), common random numbers for fair comparisons; robust optimization of a firm-capacity rule with uncertain capacity credits, the box and the budget of uncertainty, the robust counterpart derived with LP duality and checked against the worst case, the price of robustness, and an optimistic uncertainty set that makes things worse; in the exercise, the optimizer's curse where the truth is known, the counterpart by hand, the value of the stochastic solution from samples, how safe a budget is, and representative years by k-medoids | ready |
| `02_multi_objective_mga` | Two objectives, cost and CO2: the Pareto front by ε-constraints, its slope as the CO2 shadow price, the weighted sum as a carbon price (Lagrangian duality) and why its points spread unevenly, the technology mix along the front; near-optimal alternatives (MGA): ranges per technology within 1, 5 and 10 % of the optimum, and why they are not jointly achievable; both checked against PyPSA's CO2 constraint and `optimize_mga()`; in the exercise, a front with kinks you can check by hand, what a weighted sum can find, the value of nuclear and storage along the front, the front read sideways, and random-direction MGA | ready |
| 3 · time and space reduction | Representative periods and clustering, segmentation, network reduction, and what they cost in accuracy | planned |
| 4 · Benders decomposition | Master and subproblems, optimality cuts from duals, single- and multi-cut, against the extensive form | planned |
| 5 · security-constrained optimization | Preventive N-1 in the dispatch LP with LODFs, against PyPSA's security-constrained optimization | planned |

Each lesson: lecture notebook in this folder, exercises in `exercise/`, answer key in
`exercise/solutions/` (submit your own answers before opening it).
