# Portfolio project P4 — South-East Europe: cross-border flows and AC feasibility

**When:** weeks 14–15 of the course plan (about 40 of the module's 160 hours), after lessons 1–8.
**Builds on:** lessons 1–2 (Newton–Raphson, solution methods), 3 (DC approximation, PyPSA `pf()`/`lpf()`
against pandapower), 4 (PTDFs, nodal prices), 5 (zonal markets, flow-based constraints), 6 (LODFs,
N-1, security-constrained dispatch), 7 (voltage and reactive power), 8 (frequency and reserves); and your
P2 zonal model of Croatia and its neighbours. Start from a copy of your P2 repository or of
[`../01_python_for_energy_modelling/11_project_structure/template/`](../01_python_for_energy_modelling/11_project_structure/template/).
**Needs:** an ENTSO-E API token in `.env` (see M1.1) for the real-data parts.
**Closes the week-15 checkpoint:** your own Newton–Raphson matches a reference AC power flow to 10⁻⁸ p.u.
on the project network, and you can explain — with numbers from that network — how the DC
approximation differs.

## The task

Build a public GitHub repository with a **regional transmission network model** of Croatia and its
neighbours — at least Croatia, Slovenia, Hungary, Bosnia and Herzegovina and Serbia — at the 400 kV
level (220 kV where it matters for your question), run it for real hours, and use it to answer one
question. P2 treated each country as one node joined by transfer capacities; here the countries are
**networks**, and power flows by physics, not by contract. Pick one question (or propose your own of
similar size):

1. **Do DC flows explain the real cross-border flows?** For a set of real hours, inject the observed
   generation and load per country into your network, compute the DC flows, and compare the
   cross-border flows with the physical flows ENTSO-E reports. Where do the differences come from, and
   how large are the **loop flows** — flows over a border that the two countries on either side did not
   trade?
2. **Is the market's dispatch feasible in AC?** Take a dispatch from your P2 model (or a DC-optimal one)
   for a high-load and a low-load hour, run the AC power flow, and report voltages, reactive power and
   losses. Which hours and buses break the 0.95–1.05 p.u. band, and what does it take to fix them —
   reactors, capacitors, generator set points (lesson 7)?
3. **Is the regional exchange N-1 secure, and what does security cost?** Screen every single line
   outage for a set of real hours with your own LODFs, find the critical lines, and compute the cost of a
   preventive security-constrained dispatch against an unconstrained one (lesson 6). Which borders or
   corridors does the N-1 criterion constrain most?

Write the question as one sentence at the top of your README.

## Required components

| Area | What is required |
|---|---|
| **Network data** | A network you can defend: substations as buses with coordinates, lines with lengths and per-km parameters, transformers where 220 kV is included. Build it from public sources — the ENTSO-E transmission system map, OpenStreetMap power lines, or the network of PyPSA-Eur — and state which. Where parameters are not published, use typical per-km values (lesson 3: 0.028 / 0.32 Ω/km and 11.5 nF/km at 400 kV) and say so. Ratings from a cited source or a stated typical value. Between 15 and 60 buses is the right size: large enough to have loop flows, small enough to check by hand where it matters. Every dataset in `data/README.md` (source, retrieval date, licence, processing). |
| **Time-series data** | Real ENTSO-E data for your hours: load (`query_load`) and generation by type (`query_generation`) per country, physical cross-border flows (`query_crossborder_flows`) for every modelled border, and day-ahead prices where your question needs them. 15-minute data and DST handled as in P2. How country totals are **distributed over the buses** is a central modelling choice — by population, by known plant locations, by installed capacity — state it and test its effect (see *Validation*). |
| **Own tools** | Your own **Newton–Raphson** (lesson 1, sparse as in lesson 2), your own **PTDF** and **LODF** matrices (lessons 4 and 6), built from your network data — not taken from a library. Use PyPSA and pandapower as the references they are. |
| **Models** | The same network in **PyPSA** (`pf()`, `lpf()`, `optimize()` or `optimize_security_constrained()` as your question needs) and in **pandapower** (`runpp`, `rundcpp`), from one configuration file. |
| **Validation** | The template's tests plus at least **five of your own**: (1) **the checkpoint test** — your Newton–Raphson's voltages equal pandapower's to 10⁻⁸ p.u. on your network, for at least two operating points; (2) **two tools agree** — PyPSA `pf()` against pandapower `runpp` and `lpf()` against `rundcpp`, flows to 10⁻⁶ MW (lesson 3); (3) **your matrices are right** — PTDF flows equal `lpf()` flows, and LODF predictions equal a recomputation without the line, both to 10⁻⁶ MW; (4) **an energy balance** — in the AC solution, generation equals load plus losses, and in an optimisation, what consumers pay equals what generators receive plus the congestion rent (lesson 4); (5) **a sensitivity test** on your weakest assumption — the distribution of load and generation over buses, or the line parameters — showing how much your answer moves. |
| **Figures** | At least **four**, following the M1.5 conventions: **a map of the network** — buses at their coordinates, lines coloured by loading (and buses by voltage if your question is about AC) — and a figure comparing **DC with AC** flows on your network, plus two figures for your question (for question 1, modelled against observed cross-border flows over your hours). SVG in `figures/`, shown in the README. |
| **README** | Question and answer first, then the network (sources, size, a map), the data and the load-distribution assumption, the method in a few equations, validation (including the checkpoint result and a table of DC against AC: flows, losses, the largest difference), **what the model leaves out**, and how to reproduce with exact package versions. |
| **Reproducibility** | One command (or a short documented sequence) reproduces every result; no tokens, absolute paths or large data in Git; your M1.6 `audit_project` passes. |

## Traps you met in Module 04 — and must avoid here

- **Pandas aligns by label, NumPy by position.** Combining a Series in one bus order with an array in
  another gives wrong results without an error (lesson 5). Fix one bus order at the start and index every
  vector by it.
- **The slack's angle.** A solver that starts every bus at 0° converges, on a network whose slack has a
  non-zero angle, to a solution rotated by that angle (lesson 2). Start from the slack's set point.
- **Results that change under you.** pandapower writes every solution into the same result tables; take a
  `.copy()` before the next power flow (lesson 3).
- **Importing instead of building.** `import_from_pandapower_net` failed on unnamed loads and then
  returned NaN flows for the IEEE 14-bus case (lesson 3). Build both models from your own configuration.
- **Duals that are not prices.** A formulation with the generator variables inside the flow constraints
  *and* nodal balances spreads the marginal value over both; read nodal prices from the PTDF form as
  λ + Σ PTDF · μ, or from a formulation whose balance duals are the prices (lessons 4 and 5).
- **DC cannot see reactive power.** A line within its limit in DC can be overloaded in AC (lesson 3), and
  a lightly loaded 400 kV network has voltage problems DC cannot show (lesson 7).
- **Timings and tolerances.** Report solver times as ratios, not milliseconds (lesson 2), and state the
  tolerance behind every "agrees".

## Optional extensions

- **Dynamics with ANDES.** The course plan lists an introduction to [ANDES](https://pypi.org/project/andes/),
  an open-source Python package from the CURENT research centre for power flow, time-domain simulation
  and eigenvalue analysis: simulate the loss of the largest unit in your region and compare the frequency
  with lesson 8's one-area model. Not required; install it in a separate environment, record its version,
  and note its GPL v3 licence if you copy any of its code into your repository.
- **A real geographic map** with Cartopy or GeoPandas (country borders, coastline) instead of plain
  longitude–latitude axes.
- **Flow-based coupling on your network**: zonal PTDFs from your nodal ones with a stated GSK, and how
  much the GSK choice moves the cross-border constraints (lesson 5).

## Out of scope (say so in *Limitations*)

The networks outside the five countries (model them as equivalents at the borders, or fix the observed
flows to them, and say which), distribution networks, protection and stability beyond lesson 8,
investment optimisation (Module 05), and the real grid's confidential data — your network is a public
approximation, and the answer must say what that means for its conclusions.

## How P4 is assessed

| Criterion | Pass | Strong |
|---|---|---|
| Question & answer | Clear question, answered with evidence | Answer quantified and tied to a mechanism from Module 04 (loop flows, SIL, LODF corridors, congestion rent) |
| Checkpoint | Own Newton–Raphson equals pandapower to 10⁻⁸ p.u.; DC against AC explained | Agreement at several operating points; the DC–AC difference traced to losses, voltages or reactive power on named lines |
| Network | Sources stated, parameters justified, map shown | Network checked against a published figure (installed capacity, a known flow, a known line rating) |
| Data | Real ENTSO-E data, provenance recorded, load distribution stated | Load-distribution sensitivity shown and its effect on the answer quantified |
| Communication | Four correct figures, complete README | A reviewer understands the result and its limits in one minute |
| Reproducibility | Fresh clone → `pytest` and results | Versions pinned, audit clean, tagged release `v1.0` |

## Submission

Push the repository, tag it `v1.0`, and send me the link with two sentences: the question and the
answer — plus the checkpoint result (the largest voltage difference between your Newton–Raphson and
pandapower). As with P1–P3, I will review it like a consultancy reviewer or research supervisor and
return a list of what to fix before it goes into your portfolio.
