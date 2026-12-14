# 00 · Foundations: electrical engineering and maths

The physics and maths the rest of the course stands on, built from zero for someone with a software
background. It runs alongside the main modules and is finished before Module 04 (power flow) needs it.

**Weeks** 1–9, in parallel with Modules 01–03 · **Prerequisites** none

## Lessons

| Week | Lesson | What you learn | Used in |
|---|---|---|---|
| 1 | [EE-1.1 Circuits from zero](01_ee1_circuits_from_zero.ipynb) · [exercise](exercise/01_ee1_circuits_from_zero.ipynb) | Current, voltage, power vs. energy, Kirchhoff's laws, nodal analysis and the conductance matrix | M1, M4 |
| 1 | [EE-1.2 Sources, superposition, Thevenin](02_ee1_2_sources_superposition_thevenin.ipynb) · [exercise](exercise/02_ee1_2_sources_superposition_thevenin.ipynb) | Real sources, the slack bus, Thevenin equivalents, grid strength, first distribution factors | M4, M5 |
| 2 | Maths-1.2 Newton's method | Taught in [M1.3 Numerics](../01_python_for_energy_modelling/08_numerics/) | M4 |
| 2 | [EE-2.1 AC, phasors, impedance](03_ee2_1_ac_phasors_impedance.ipynb) · [exercise](exercise/03_ee2_1_ac_phasors_impedance.ipynb) | RMS values, phasors as complex numbers, impedance, the admittance matrix (Y-bus) | M4 |
| 2 | [EE-2.2 Active, reactive and complex power](04_ee2_2_active_reactive_complex_power.ipynb) · [exercise](exercise/04_ee2_2_active_reactive_complex_power.ipynb) | P, Q and S, power factor, P = V₁V₂ sin δ / X, how good the DC approximation is | M2, M4 |
| 3 | [EE-2.3 AC power flow](05_ee2_3_ac_power_flow.ipynb) · [exercise](exercise/05_ee2_3_ac_power_flow.ipynb) | Bus types, the power flow equations, Newton's method against pandapower, the loadability limit | M4 |
| 4 | [EE-3.1 Three-phase and per-unit](06_ee3_1_three_phase_per_unit.ipynb) · [exercise](exercise/06_ee3_1_three_phase_per_unit.ipynb) | Balanced three-phase systems, the per-phase equivalent, per-unit values and base changes | M4 |
| 4–5 | [Maths-2 LP geometry and duality](09_maths2_lp_geometry_duality.ipynb) · [exercise](exercise/09_maths2_lp_geometry_duality.ipynb) | Feasible regions and vertices, shadow prices, the dual LP, prices as duals, the same model in PyPSA | M2, M3, M4 |
| 5 | [EE-3.2 Transmission line models](07_ee3_2_transmission_line_models.ipynb) · [exercise](exercise/07_ee3_2_transmission_line_models.ipynb) | Line parameters, the π model, line charging, the Ferranti effect, surge impedance loading | M4 |
| 6 | [EE-3.3 Transformers and the Y-bus](08_ee3_3_transformers_and_ybus.ipynb) · [exercise](exercise/08_ee3_3_transformers_and_ybus.ipynb) | Tap ratios, phase-shifting transformers, a Y-bus built from data and matched with pandapower | M4 |
| 6–7 | [Maths-3 Lagrangians and KKT](10_maths3_lagrangians_kkt.ipynb) · [exercise](exercise/10_maths3_lagrangians_kkt.ipynb) | Economic dispatch, equal incremental cost, KKT conditions, nodal prices and congestion rent | M3, M4, M5 |

Lessons are numbered in the order they were written; follow the **Week** column.

## Setup

`pip install -r requirements.txt` from the repo root ([setup](../README.md#setup)). From EE-2.3 on, the
lessons also use pandapower, which is included.
