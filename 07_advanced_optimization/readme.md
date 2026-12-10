# 07 · Advanced optimization

## How to use this module

Weeks 20–21 of the course plan: the level-3 methods that the final project (P6) needs. Prerequisites:
Module 03 (LP, duality, Linopy), Module 04 (PTDFs, LODFs, N-1) and Module 05 (the expansion model, scenarios
and adequacy). Setup: `pip install -r requirements.txt` from the repo root.

`optimization_data.py` reuses Module 05's data: technology-data v0.16.0 through `expansion_data.py`
(downloaded once and cached in `05_system_expansions/.cache/`; GPL-3.0, not copied into this MIT-licensed
repository) and the synthetic Croatian demand, solar and wind profiles, whose seeds choose the weather year.
It also holds Module 05 lesson 6's two-stage expansion model as `build()`, checked there against PyPSA, so
that each lesson here can concentrate on its method, and Module 05 lesson 4's five-bus network as `five_bus_network()`.
The lessons' reading list is in [`../FURTHER_LEARNING.md`](../FURTHER_LEARNING.md).

| Lesson | Topic | Status |
|---|---|---|
| `01_stochastic_robust` | Futures as samples: the sample average approximation, in-sample against out-of-sample cost, the optimizer's curse (exact, as a wait-and-see bound), common random numbers for fair comparisons; robust optimization of a firm-capacity rule with uncertain capacity credits, the box and the budget of uncertainty, the robust counterpart derived with LP duality and checked against the worst case, the price of robustness, and an optimistic uncertainty set that makes things worse; in the exercise, the optimizer's curse where the truth is known, the counterpart by hand, the value of the stochastic solution from samples, how safe a budget is, and representative years by k-medoids | ready |
| `02_multi_objective_mga` | Two objectives, cost and CO2: the Pareto front by ε-constraints, its slope as the CO2 shadow price, the weighted sum as a carbon price (Lagrangian duality) and why its points spread unevenly, the technology mix along the front; near-optimal alternatives (MGA): ranges per technology within 1, 5 and 10 % of the optimum, and why they are not jointly achievable; both checked against PyPSA's CO2 constraint and `optimize_mga()`; in the exercise, a front with kinks you can check by hand, what a weighted sum can find, the value of nuclear and storage along the front, the front read sideways, and random-direction MGA | ready |
| `03_time_space_reduction` | Each reduction judged by the plan it produces, operated for the full hourly year (loss of load and true cost, after Göke and Kendziorski, 2022): averaged steps as a lower bound and what six-hour steps did to lessons 1 and 2, chronological segments of different lengths, representative days by k-medoids and why their good cost estimate hides a bad plan, adding the days on which the plan fails; merging buses with PyPSA's spatial clustering and why plant locations inside a zone matter; checked against PyPSA's `resample()`, `from_snapshot_map()` and `cluster_by_busmap()`; in the exercise, averaging by hand, seasonal storage lost by grouped days and kept by linked ones, how few hours a good plan needs, how far lesson 2's front moved, and placing a zone's capacity on real buses | ready |
| `04_benders_decomposition` | Lesson 1's eight-year capacity expansion split into a master problem (investment) and one operating subproblem per year: the extensive form and how its solve time grows with the years, optimality cuts from the duals of the fixed plan and checked by finite differences, the cut slope as minus the scarcity rent (checked against PyPSA's prices), multi-cut Benders converging to the extensive-form cost, serial and parallel time, and when decomposition pays; in the exercise, Benders by hand on a two-year toy, a cut read as an investor's operating profit, single- against multi-cut, reusing cuts after battery costs fall, and how iterations and time scale with the years | ready |
| `05_security_constrained` | N-1 in expansion planning over a whole year on Module 05 lesson 4's five-bus network (Module 04 lesson 6 secured one hour on a fixed grid): the N-1 constraint with line capacities as variables, screening every outage in every step with the LODFs and checking the worst case with a power flow without the line, why a uniform 70 % rating (PyPSA-Eur's default) is neither secure nor efficient, explicit N-1 with PyPSA's `optimize_security_constrained` and its constraints read row by row, and constraint generation on PyPSA's own Linopy model reaching the same optimum with a fifth of the N-1 rows; in the exercise, LODFs from PyPSA's PTDFs, which N-1 rows bind, a sweep of uniform margins, emergency ratings in planning, and what fixed reactances hide | ready |

Each lesson: lecture notebook in this folder, exercises in `exercise/`, answer key in
`exercise/solutions/` (submit your own answers before opening it).
