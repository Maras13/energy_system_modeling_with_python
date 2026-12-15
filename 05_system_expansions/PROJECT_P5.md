# Portfolio project P5 — Croatia's power system to 2050: expansion under uncertainty

**When:** weeks 17–18 of the course plan (about 40 of the module's 120 hours), after lessons 1–6.
**Builds on:** lessons 1 (annuities, LCOE, screening curves), 2 (the expansion LP, zero profit, value
factors), 3 (storage with separate power and energy, Power-to-X), 4 (transmission expansion with KVL),
5 (CO₂ caps and prices, multi-period investment, myopic planning), 6 (scenarios, stochastic planning,
adequacy); your P3 dispatch model (reservoir hydro) and, for question 3, your P4 network.
Start from a copy of your P3 or P4 repository or of
[`../01_python_for_energy_modelling/11_project_structure/template/`](../01_python_for_energy_modelling/11_project_structure/template/).
**Needs:** an ENTSO-E API token in `.env` (see M1.1) for demand and installed capacities, and an
internet connection for technology-data and the renewable profiles.
**Leads into week 23:** after Module 09 (weeks 19–22), Assessment 2 covers weeks 12–18, and the
final-project proposal is due the same week. P6 ends with expansion under uncertainty, so the model you build here is its starting point.

## The task

Build a public GitHub repository with a **capacity expansion model of Croatia** — your **own Linopy
model** and a **PyPSA model** from the same configuration — that starts from **today's power plants**
(brownfield, lesson 2's exercise) and uses real demand and several weather years. Use it to answer one
question. Lessons 1–6 planned a stylised system from nothing; here the hydro fleet, the existing gas
plants and the neighbours are part of the answer. Pick one question (or propose your own of similar
size):

1. **What should Croatia build by 2030, and is the plan robust?** Define at least four futures (gas and
   CO₂ prices, demand growth, weather), plan for each, test every plan in every future, and solve a
   **two-stage stochastic** plan (lesson 6). Which capacities are **no-regret** — built in every plan —
   and what are the expected value of perfect information and the value of the stochastic solution?
2. **What does the path to a clean power system cost, and what decides it?** Plan 2030, 2040 and 2050
   with vintages, lifetimes, falling costs and a falling CO₂ cap (lesson 5). Trace the CO₂ price each
   period's cap implies, compare perfect foresight with myopic planning, and measure what the existing
   hydro fleet is worth to the path (the plan with and without it).
3. **Grid or storage for southern solar?** On your P4 network reduced to a few nodes (Dalmatia, Zagreb,
   Slavonia and the neighbours, or a zoning you justify), plan solar, wind, batteries and line
   reinforcements together with Kirchhoff's voltage law (lesson 4). When does a line beat a battery,
   and who earns the congestion rent?

Write the question as one sentence at the top of your README.

## Required components

| Area | What is required |
|---|---|
| **Data** | **Demand:** real hourly Croatian load from ENTSO-E (`10YHR-HEP------M`, `query_load`) for at least one full year, with 15-minute data and DST handled as in P2. **Renewables:** hourly solar and wind capacity factors for Croatian locations from Renewables.ninja, PVGIS or ERA5, for **at least three weather years** — not the course's synthetic profiles. **Existing plants:** installed capacity by type (`query_installed_generation_capacity`) plus the plants your question needs by name (reservoir and run-of-river hydro, pumped storage, gas, Croatia's half share of Krško in Slovenia), with retirement years where they matter. **Hydro:** reservoir inflows as estimated in P3, stated as a proxy. **Costs:** PyPSA technology-data v0.16.0 (downloaded and cached as in `expansion_data.py`, not committed: it is GPL-licensed), with currency years checked; fuel prices, CO₂ price or cap, WACC and VoLL each cited or clearly stated as an assumption. **Neighbours:** imports and exports as priced offers or fixed to observed flows (P2) — a choice to justify. Every dataset in `data/README.md` (source, retrieval date, licence, processing). |
| **Own model** | A Linopy LP written by you, built from the YAML configuration: annualised investment (CRF and FOM) for new capacity, **existing capacity** at no investment cost (and its retirement), hourly or K-hour dispatch with a balance per node, storage with **separate charging power, discharging power and energy** (lesson 3), reservoir hydro with inflow and a water balance (P3), load shedding at a stated VoLL, and a CO₂ cap or price. Then what your question needs: scenarios with shared first-stage capacities (question 1), periods with vintages and discount weights (question 2), or lines with KVL and extendable capacity (question 3). Prices, CO₂ prices and water values read as duals, with Linopy's signs and the K (and W) scaling documented. |
| **PyPSA model** | The same system in PyPSA from the same configuration: `Store` with two `Link`s for storage (and the inverter constraint through `extra_functionality`), `StorageUnit` with `inflow` for the reservoir, `GlobalConstraint` for CO₂, and `n.set_scenarios()`, `investment_periods` or extendable `Line`s as your question needs. |
| **Validation** | The template's tests plus at least **six of your own**: (1) **two models agree** — own objective and every built capacity equal PyPSA's to a relative tolerance of 10⁻⁶ (with the objective constant of existing capacity handled, lesson 4); (2) **zero profit** — every technology built at a positive capacity earns exactly its annualised cost from the prices, to 10⁻⁶ (lesson 2): in expectation over futures for question 1, per vintage over its life for question 2; (3) **a case by hand** — a two-technology version of your model whose capacities follow from a screening curve you draw on paper (lesson 1), in `docs/screening_by_hand.md`; (4) **an accounting identity** — what consumers pay equals the system cost plus the CO₂ rent (and the congestion rent with a network, lessons 4 and 5); (5) **time resolution** — your chosen K-hour steps or representative periods against hourly resolution on a subset, and how much the answer moves (lesson 2's exercise); (6) **out-of-sample adequacy** — the plan tested in weather years it was not planned on, with LOLE and EENS reported (lesson 6). |
| **Figures** | At least **four**, following the M1.5 conventions: **the capacity mix** per scenario or per period, against today's; **a cost breakdown** (investment, fuel, CO₂, unserved energy); **one hard week** — the calm, dark winter week of your plan — with dispatch, storage level and price; and one figure for your question (a regret or trade-off chart, the CO₂ price path, or a network map with reinforcements). SVG in `figures/`, shown in the README. |
| **README** | Question and answer first, then the system (what exists today, with sources), an **assumptions table** (every cost, price, rate and VoLL with its source), the method in a few equations, validation (including the agreement with PyPSA and the out-of-sample adequacy), **what the model leaves out**, and how to reproduce with exact package versions. |
| **Reproducibility** | One command (or a short documented sequence) reproduces every result; no tokens, absolute paths, large data or GPL tables in Git; your M1.6 `audit_project` passes. State the runtime of the full run. |

## Traps you met in Module 05 — and must avoid here

- **Currency years.** technology-data mixes currency years across rows; a value in 2020 EUR next to one
  in 2025 EUR gives a wrong mix without an error. `tech_parameters()` refuses the mix — keep that guard.
- **Per kW, per MW, per year.** Investment is per kW, FOM a percentage of investment per year, and the
  annuity needs the lifetime: check one technology's annual cost by hand before you trust the table.
- **Duals that are prices times something.** With K-hour steps, a balance dual is the price times K;
  in a multi-period model also times the discount weight W (lessons 4 and 5). Divide before you report.
- **PyPSA counts a period's cap over all its years.** A multi-period `GlobalConstraint` needs the
  yearly cap times the period's years, and its `mu` converts as `mu × years / W` (lesson 5).
- **Existing capacity in PyPSA's objective.** `capital_cost` on existing `p_nom` or `s_nom` adds a
  constant; compare objectives with the constant handled the same way in both models (lesson 4).
- **Zero reactances.** `optimize_transmission_expansion_iteratively` in PyPSA 1.2.4 needs `s_nom_opt`
  preset to `s_nom`, or the updated reactances become zero (lesson 4).
- **One weather year is a forecast of nothing.** A plan sized on one year sheds load in others
  (lesson 6). Plan on several years, test on the ones you held out.
- **The last tonnes and VoLL.** At a cap of zero, the CO₂ dual is set by VoLL, not by any technology
  (lesson 5). Do not report it as a CO₂ price.
- **The average future.** Planning for mean inputs is not planning for uncertainty; the value of the
  stochastic solution measures the difference (lesson 6).

## Optional extensions

- **The neighbours as nodes.** Slovenia, Hungary, Bosnia and Herzegovina and Serbia as their own
  nodes with their existing plants, so that imports are planned instead of fixed.
- **Hydrogen.** An electrolyser, a store and a turbine (lesson 3), and the CO₂ cap at which hydrogen
  enters the Croatian plan.
- **PyPSA-Eur.** Compare your Croatian capacities with a PyPSA-Eur run for the region at a similar CO₂
  target, and explain the main difference.
- **Energy efficiency.** Efficiency measures as a resource that competes with supply (lesson 7), with a
  heat-pump measure costed from technology-data, and what the Energy Efficiency Directive's savings would
  change in your plan.
- **Risk.** A CVaR objective (lesson 6's challenge) and the trade-off between expected cost and the
  worst future.

## Out of scope (say so in *Limitations*)

AC power flow and voltages (Module 04, P4), unit commitment and reserves in the expansion model,
distribution networks, other sectors beyond an optional hydrogen link, and decisions over time beyond
two stages or three periods. Your existing-plant list is a public approximation; say what that means
for the answer.

## How P5 is assessed

| Criterion | Pass | Strong |
|---|---|---|
| Question & answer | Clear question, answered with evidence | Answer quantified and tied to a mechanism from Module 05 (zero profit, the CO₂ dual, regret, value of the stochastic solution, congestion rent) |
| Two models | Own Linopy model equals PyPSA to 10⁻⁶; zero profit shown | Zero profit shown per technology and per scenario or vintage, with the duals' scaling explained |
| Data | Real demand, three weather years, existing plants, cited costs | Existing system checked against a published figure (installed capacity, annual generation by type, annual demand) |
| Uncertainty & adequacy | At least one sensitivity; out-of-sample LOLE and EENS reported | The answer's robustness quantified (regret, EVPI or VSS, or a range across weather years) |
| Communication | Four correct figures, complete README with assumptions table | A reviewer understands the result and its limits in one minute |
| Reproducibility | Fresh clone → `pytest` and results | Versions pinned, audit clean, runtime stated, tagged release `v1.0` |

## Submission

Push the repository, tag it `v1.0`, and send me the link with two sentences: the question and the
answer — plus the agreement between your model and PyPSA (the largest relative difference in objective
and capacities). As with P1–P4, I will review it like a consultancy reviewer or research supervisor and
return a list of what to fix before it goes into your portfolio.
