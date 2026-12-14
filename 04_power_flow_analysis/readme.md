# 04 · Power flow analysis

How power actually moves through a meshed grid, and what that means for prices and security. You write
your own AC power flow, derive the DC approximation, and use it for nodal prices, market coupling and
N-1 security, then return to AC for voltages and to time for frequency.

**Weeks** 12–15 · **Prerequisites** [EE-2.3](../00_foundations/05_ee2_3_ac_power_flow.ipynb), [EE-3.2](../00_foundations/07_ee3_2_transmission_line_models.ipynb), [EE-3.3](../00_foundations/08_ee3_3_transformers_and_ybus.ipynb) and Module 03's duality · **Project** [P4](PROJECT_P4.md) · **Checkpoint** week 15: your own Newton–Raphson matches pandapower to 10⁻⁸ p.u., and you can explain how the DC approximation differs

## Lessons

| Lesson | What you learn |
|---|---|
| [1 · Newton–Raphson power flow](01_newton_raphson_power_flow.ipynb) · [exercise](exercise/01_newton_raphson_power_flow.ipynb) | The AC power flow equations, your own Newton–Raphson matched with pandapower on the IEEE 14-bus system, losses, the loadability limit |
| [2 · Solution methods](02_solution_methods.ipynb) · [exercise](exercise/02_solution_methods.ipynb) | Gauss–Seidel and fast decoupled load flow, cost per iteration vs. number of iterations, where decoupling breaks down |
| [3 · DC approximation](03_dc_approximation.ipynb) · [exercise](exercise/03_dc_approximation.ipynb) | The DC power flow and its assumptions, DC vs. AC, PyPSA's `pf()` and `lpf()` against pandapower on a Croatian 400 kV network |
| [4 · Congestion and nodal prices](04_congestion_and_nodal_prices.ipynb) · [exercise](exercise/04_congestion_and_nodal_prices.ipynb) | PTDFs and loop flows, nodal prices from the duals, your LP equal to PyPSA, congestion rent vs. cost of congestion |
| [5 · Market coupling](05_market_coupling.ipynb) · [exercise](exercise/05_market_coupling.ipynb) | Zonal markets and redispatch, transfer capacities vs. flow-based constraints, GSKs and zone borders |
| [6 · Redispatch and N-1](06_redispatch_and_n_minus_1.ipynb) · [exercise](exercise/06_redispatch_and_n_minus_1.ipynb) | The N-1 criterion, LODFs, contingency analysis, security-constrained dispatch in PyPSA, the cost of security |
| [7 · Voltage and reactive power](07_voltage_and_reactive_power.ipynb) · [exercise](exercise/07_voltage_and_reactive_power.ipynb) | Lines that produce and consume reactive power, high voltages at light load, sizing and placing a shunt reactor |
| [8 · Frequency and reserves](08_frequency_and_reserves.ipynb) · [exercise](exercise/08_frequency_and_reserves.ipynb) | The swing equation and inertia, your own frequency simulation, reserves from FCR to aFRR, the 2021 system separation |

[`power_flow.md`](power_flow.md) is a reading guide with textbook references.

## Project P4

[`PROJECT_P4.md`](PROJECT_P4.md): a regional network of Croatia and its neighbours. Compare DC flows with
observed cross-border flows, check AC feasibility, or price N-1 security. It closes the week-15 checkpoint.

## Setup

`pip install -r requirements.txt` from the repo root ([setup](../README.md#setup)). Answer keys are in
`exercise/solutions/`; open them after you have written your own answers.
