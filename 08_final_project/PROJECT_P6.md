# Portfolio project P6 — Croatia and South-East Europe: an integrated study

**When:** weeks 26–28 of the course plan (120 hours). The proposal is due in week 23, the week of
Assessment 2, and comes back reviewed before week 26.
**Builds on:** the whole course:
- P1 (the data pipeline), P2 (the zonal market), P3 (dispatch with hydro and storage);
- P4 (the network, N-1, AC power flow), P5 (expansion under uncertainty, your own Linopy model);
- Module 07 (stochastic and robust planning, near-optimal alternatives, time and space reduction, Benders
  decomposition, security-constrained optimization).

Start from a copy of your P5 repository. [`p6_starter.ipynb`](p6_starter.ipynb) runs the whole chain once
on the course's synthetic five-bus network in about a minute and a half: copy its structure, not its numbers.
**Needs:** an ENTSO-E API token in `.env` (see M1.1), and an internet connection for technology-data and
the renewable profiles.
**Closes the week-28 checkpoint:** the final project reviewed to consultancy or research standard.

## The task

Build a public GitHub repository that answers **one question** about Croatia and its neighbours with
the **whole chain** of the course:

> data → market → dispatch → AC feasibility → expansion under uncertainty

Each project so far answered a question with one link of that chain. P6 joins them, so that a plan is
not only cheap on paper: it must also clear in a market, be dispatched securely, hold its voltages, and
stay adequate in years it was not planned for. Where a later stage finds a problem, the plan changes:
the chain is a loop, not a line.

Pick one question, or propose your own of similar size in the proposal:

1. **A secure and robust plan for Croatia in 2035.**
   - **Plan:** on your P4 network reduced to 10–30 buses with the neighbours, plan generation, storage
     and lines over at least three weather years and two fuel and CO₂ futures, with N-1 (Module 07
     lessons 1 and 5).
   - **Answer:** what security costs, what robustness costs, and which investments are no-regret.
2. **Dalmatia's solar and wind: grid, storage or curtailment?**
   - **Plan:** plan the south with N-1, then map the near-optimal alternatives within a few per cent
     of the optimum (Module 07 lesson 2).
   - **Answer:** which decisions are firm, because every good plan contains them, and which are open to
     negotiation; what each choice means for redispatch and for voltages in the south at low load.
3. **Interconnectors as insurance.**
   - **Plan:** value new cross-border capacity between Croatia and Slovenia, Hungary, Bosnia and
     Herzegovina or Serbia under weather and gas-price uncertainty, stochastic or robust (Module 07
     lesson 1). Use time reduction or Benders decomposition to keep it tractable (lessons 3 and 4).
   - **Answer:** who gains: consumers in each country, producers, and the congestion rent.

Write the question as one sentence at the top of your README.

## The proposal (week 23)

Work through the [project-management lesson](01_project_management.ipynb) first: its exercise plans
your three weeks and tests your fallback.

One page in `docs/proposal.md`:

- **The question** in one sentence, and who would act on the answer and how.
- **The system boundary:** countries, buses, technologies, the target year or years, the time resolution.
- **The data:** each dataset with its source and its status: downloaded, token working, gaps found (P1, P2).
- **The method, stage by stage:** for every link of the chain, and which Level-3 method from Module 07
  your question needs, and why that one.
- **The validation plan:** which tests, against which reference values.
- **Three figures** you expect to show, sketched by hand.
- **Risks and the fallback:** what you will cut if runtime or data fail (fewer buses, coarser steps,
  fewer futures). Decide it now, not in week 28.
- **A timeline** over weeks 26–28.

You get the proposal back with comments. Changing the question later needs a new proposal.

## Required components

| Area | What is required |
|---|---|
| **Data** | Real hourly demand from ENTSO-E for **at least three years**, with renewable profiles from Renewables.ninja, PVGIS or ERA5 for **the same calendar years**, so that cold, calm, dark weeks stay together. Existing plants of Croatia and the neighbours you model (P5), hydro inflows as in P3, costs from technology-data v0.16.0 (cached, not committed). Observed day-ahead prices and physical cross-border flows of **one past year**, used to validate the market and network stages. Every dataset in `data/README.md` (source, retrieval date, licence, processing). |
| **Network** | Your P4 network **reduced** to 10–30 buses including the neighbours (Module 07 lesson 3), with the reduction **validated**: flows and prices of the reduced and the full network for a set of real hours, and the largest difference stated. |
| **Expansion under uncertainty** | One plan for **at least three weather years and two futures** (fuel and CO₂ prices, demand), with shared capacities (Module 05 lesson 6, Module 07 lesson 1). Then **one Level-3 method** that your question needs: N-1 (lesson 5), robust planning (lesson 1), near-optimal alternatives (lesson 2), Benders decomposition (lesson 4), or time reduction judged by the plan it produces (lesson 3). Your **own Linopy model** from P5 must agree with PyPSA on the version of the plan without the Level-3 method. |
| **Market** | The plan in the market design of your question: one bidding zone per country with transfer capacities or flow-based constraints (P2, Module 04 lesson 5). **First** reproduce the observed prices of your past year with today's system, and state the error. |
| **Dispatch** | The plan dispatched **securely and nodally** in held-out years, with hydro and storage (P3): the **redispatch** cost against the market, and **adequacy** (LOLE and EENS) against a stated reliability standard (Module 05 lesson 6). |
| **AC feasibility** | AC power flows for **at least three critical steps**: the heaviest flows, the lowest load (overvoltage from line charging), and the step after the worst outage. Report voltages, reactive power and losses, and what fixes any violation: reactive compensation, generator set points, a line (Module 04 lesson 7). |
| **Validation** | The template's tests plus at least **eight of your own**: (1) **own model = PyPSA** to 10⁻⁶ in objective and every capacity; (2) **zero profit** in expectation for every built technology; (3) **N-1** — the plan's dispatch screened with your LODFs, and the LODFs checked against a recomputation without the line (if your plan uses N-1; otherwise the security of your plan, reported); (4) **the market** reproduces a past year's prices, with the error stated; (5) **the reduced network** against the full one; (6) **time resolution** — your steps against hourly on a subset, judged by the plan operated hourly (Module 07 lesson 3); (7) **out-of-sample adequacy** in held-out years; (8) **AC against DC** on the critical steps, with generation = load + losses. Add an **accounting identity** where your question has rents: what consumers pay = system cost + CO₂ rent + congestion rent. |
| **Figures** | At least **six**, following the M1.5 conventions: **a map** of the network with the planned reinforcements; **the capacity mix** per future against today's; **a cost breakdown**; **the hard week** (dispatch, storage, prices); **out-of-sample adequacy**; and one figure for your question (regret, near-optimal ranges, the value of an interconnector). SVG in `figures/`. |
| **Report** | The README (question and answer first) and a **report** of 6–10 pages in `docs/report.md` (or a PDF built from it). It contains an **executive summary** of at most 200 words with the answer, its main number and its main risk, then the system and assumptions table, the method in equations, results, validation, **limitations**, and **what would change the answer**: the sensitivity that moves it most. |
| **Reproducibility** | One command (or a short documented sequence) reproduces every result from a fresh clone; versions pinned; runtime of the full run stated; no tokens, absolute paths, large data or GPL tables in Git; your M1.6 `audit_project` passes. |

## Traps from Module 07 — and from the chain

- **In-sample cost is optimistic.** A plan fitted to its scenarios looks better on them than it will be
  (lesson 1). Report cost and adequacy in years and futures the planner did not see; the starter shows
  the gap.
- **Weather and demand belong together.** Mixing the weather of one year with the demand of another
  removes the cold, calm weeks that size the system.
- **A good cost estimate can hide a bad plan.** Judge reduced time resolution by the plan operated at
  full resolution, not by the cost the reduced model reports (lesson 3).
- **Near-optimal ranges are not a menu.** Each technology's range is reachable on its own, not all at
  once (lesson 2).
- **Degenerate duals.** A variable fixed by an equality and still bounded below shares its dual with the
  bound; free the bound before reading a Benders cut (lesson 4).
- **A uniform derating is not N-1.** It is neither secure nor efficient where corridors are radial
  (lesson 5), and LODFs assume reactances that expansion changes (lesson 5's exercise).
- **Weights and durations.** With several years in one model, a step's objective weight is K/N while
  its duration is still K hours. Keep them apart in storage balances, energy totals and prices read
  from duals.
- **The objective constant.** PyPSA leaves the cost of the existing capacity of extendable components out of its
  objective (`n.objective_constant`); handle it the same way in your own model.
- **Stages that do not talk.** A market that clears a plan which cannot be dispatched securely, or a
  secure dispatch that breaks voltages, is a result: feed it back into the plan, and report what
  changed.

## Planning the three weeks

| Week | Done at the end |
|---|---|
| 26 | Data and reduced network validated; the market reproduces your past year; the expansion runs end to end at coarse resolution |
| 27 | Futures and the Level-3 method complete; secure dispatch, redispatch and adequacy in held-out years; AC on the critical steps |
| 28 | All tests passing, figures, report, review; tag `v1.0` |

## Optional extensions

- **Corrective security:** redispatch after an outage, with emergency ratings, instead of preventive N-1.
- **Sector coupling:** heat pumps or hydrogen in Croatia, and what they do to the plan.
- **PyPSA-Eur:** compare your plan with a PyPSA-Eur run for the region, and explain the main difference.
- **Unit commitment:** the plan's hardest weeks with minimum loads and start-up costs (Module 03).
- **Risk:** a CVaR objective and the trade-off between expected cost and the worst future.

## Out of scope (say so in *Limitations*)

Dynamic stability beyond the swing equation of Module 04 lesson 8, distribution networks, strategic
bidding, and decisions over more than two stages or three periods. Your network and plant data are
public approximations; say what that means for the answer.

## How P6 is assessed

| Criterion | Pass | Strong |
|---|---|---|
| Question & answer | Clear question, answered with evidence from every stage of the chain | Answer quantified, tied to a mechanism, with the sensitivity that would change it |
| The chain | Every stage runs and feeds the next | Every stage validated against a reference (observed prices, the full network, hourly resolution, AC) and the loop closed at least once |
| Uncertainty | At least two futures and three weather years; adequacy out of sample | Robustness quantified (regret, EVPI or VSS, near-optimal ranges) and the in-sample optimism measured |
| Level-3 method | Applied correctly | Its effect on the answer measured against the simpler method |
| Validation | At least eight tests of your own pass | One test shown to catch a planted error |
| Communication | Report, six correct figures, complete README | An executive summary a decision-maker can act on in two minutes |
| Reproducibility | Fresh clone → `pytest` and results | Versions pinned, audit clean, runtime stated, tagged release `v1.0` |

## Submission

Push the repository, tag it `v1.0`, and send me the link with four lines:
- the question;
- the answer in two sentences;
- the largest relative difference between your own model and PyPSA;
- the out-of-sample LOLE of your plan.

As with P1–P5, I will review it like a consultancy reviewer or research supervisor and return a list of
what to fix. The week-28 checkpoint passes when that list is closed.
