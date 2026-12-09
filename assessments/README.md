# Assessments

Two assessments check the course at its halfway points (course plan, *Checkpoints*): **Assessment 1** in
week 11 covers weeks 1–11, **Assessment 2** in week 19 covers weeks 12–18. A missed or failed
assessment is closed in the next review week before moving on.

## Assessment 1 — weeks 1–11

[`assessment_1.ipynb`](assessment_1.ipynb): eight tasks across the foundations track (EE and maths),
Module 01 (Python and data), Module 02 (markets), Module 03 (linear programming and operations) and the
forecasting module. **6 hours, 100 points, pass mark 60.**

**Rules**

- Open book — your notes, the course notebooks and library documentation — but your own work: no
  help from other people or AI assistants.
- Every function must run from a fresh kernel in the course environment (`pip install -r requirements.txt`).
- The test cells check that results are **consistent** (energy conserved, the power triangle closing,
  the KKT pattern holding) — not that they are right. Passing all tests does not mean full marks.
- Written answers are short, precise and in your own words; they carry as many points as the code.
- Submit the notebook run from top to bottom. The answer key in [`solutions/`](solutions/) is opened only
  after marking.

**Marking**

| Task | Topic | Points | Full marks need |
|---|---|---|---|
| 1 | Three-phase power and power-factor correction | 8 | Correct S, Q, I and capacitor; why the operator cares about current, not energy |
| 2 | Newton's method on a power-flow equation | 8 | Converging Newton iteration with a guard for infeasible P; the maximum-transfer limit explained physically |
| 3 | 15-minute data across both clock changes | 12 | Gaps found and filled, energy conserved, 23- and 25-hour days identified; what tz-naive handling breaks |
| 4 | Market clearing as a welfare LP; carbon switching price | 12 | Correct price with the dual's sign handled; accepted and rejected bids explained; switching price |
| 5 | Dispatch LP with a ramp limit | 16 | Own LP = PyPSA to 10⁻⁶; the negative price derived from the binding ramp constraint with KKT |
| 6 | A reservoir and its water value | 12 | Water value as a positive dual; KKT pattern; why a zero-price offer misuses water |
| 7 | Code review of a leaky forecast | 18 | All three leaks named with their effect; an honest forecast (time split, available features, temperature forecast); a clear message to the colleague |
| 8 | Newsvendor decision and brief | 14 | Correct quantile and direction; the saving; a brief under 120 words with recommendation, number and risk |

Within each task, about half the points are for working code and correct numbers and half for the
explanation. Partial credit is given for a correct method with an arithmetic slip, and for a clearly
reasoned answer that reaches a wrong number.

## Assessment 2 — weeks 12–18

[`assessment_2.ipynb`](assessment_2.ipynb): eight tasks across Module 04 (power flow, nodal prices, N-1,
frequency) and Module 05 (investment economics, expansion with storage, CO₂ targets, uncertainty and
adequacy). **6 hours, 100 points, pass mark 60.** The rules are those of Assessment 1.

**Marking**

| Task | Topic | Points | Full marks need |
|---|---|---|---|
| 1 | Newton–Raphson on three buses, and what DC misses | 12 | Converging polar Newton–Raphson with the slack covering loads and losses; DC's error traced to losses, r/x and voltages, with its direction |
| 2 | PTDFs, a congested line and nodal prices | 14 | Correct PTDFs and dispatch; prices from the duals with signs handled; the 80 €/MWh at bus 2 derived from the redispatch that keeps the line at its limit; congestion rent = shadow price × limit |
| 3 | LODFs and the N-1 criterion | 12 | LODFs that reproduce the recomputed flows; both overloading outages named; why an almost empty line takes a whole bus's load |
| 4 | An island's frequency after a trip | 10 | Euler simulation matching the closed-form RoCoF and settled deviation; what inertia changes and what it does not; why the island differs from the interconnection |
| 5 | Annuities, LCOE and screening curves | 10 | Correct fixed costs and break-even hours at both rates; why nuclear's break-even moves most; what screening curves leave out |
| 6 | An expansion LP with storage, and zero profit | 16 | Working LP with separate battery power and energy; zero profit shown for every technology from the duals; the KKT reason and what a second battery would earn |
| 7 | A CO₂ cap, its price and who pays | 12 | CO₂ price from the dual; the Lagrangian identity and the CO₂ rent shown; why cap and price can give different capacities; who receives the rent |
| 8 | A plan under uncertainty, a reliability standard and a brief | 14 | Expected cost, regret, both choices and the EVPI; the reliability standard both ways; a brief under 120 words with recommendation, numbers and risk |

Within each task, about half the points are for working code and correct numbers and half for the
explanation, with partial credit as in Assessment 1.
