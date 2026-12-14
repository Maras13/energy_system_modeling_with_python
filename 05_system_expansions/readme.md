# 05 · System expansion

What to build, where and when. You put investment and a year of hourly operation into one model, then
add storage, transmission, CO₂ targets, several decades, uncertain futures and energy efficiency, each
time checking your own model against PyPSA.

**Weeks** 16–18 · **Prerequisites** Module 03 (LP, duals, PyPSA dispatch) and Module 04 (networks, nodal prices, N-1) · **Project** [P5](PROJECT_P5.md)

## Lessons

| Lesson | What you learn |
|---|---|
| [1 · Investment economics](01_investment_economics.ipynb) · [exercise](exercise/01_investment_economics.ipynb) | NPV, annuities, WACC, LCOE from technology-data and what it leaves out, screening curves |
| [2 · Capacity expansion](02_capacity_expansion.ipynb) · [exercise](exercise/02_capacity_expansion.ipynb) | Investment and hourly dispatch in one LP, checked against screening curves and PyPSA; prices, zero profit, market value |
| [3 · Storage and Power-to-X](03_storage_power_to_x.ipynb) · [exercise](exercise/03_storage_power_to_x.ipynb) | Batteries and hydrogen sized in power and energy, storage screening curves, the value of stored energy, seasonal storage |
| [4 · Transmission expansion](04_transmission_expansion.ipynb) · [exercise](exercise/04_transmission_expansion.ipynb) | Plants and lines in one LP on a five-bus Croatian network, copper plate vs. today's grid, Kirchhoff's law in expansion |
| [5 · CO₂ targets and multi-period planning](05_co2_targets_multi_period.ipynb) · [exercise](exercise/05_co2_targets_multi_period.ipynb) | A CO₂ cap and its price, abatement cost curves, investing over 2030–2050, perfect foresight vs. myopic planning |
| [6 · Scenarios and adequacy](06_scenarios_adequacy.ipynb) · [exercise](exercise/06_scenarios_adequacy.ipynb) | Four futures, regret, two-stage stochastic planning, EVPI and VSS, LOLE and EENS, reliability standards, weather years |
| [7 · Energy efficiency](07_energy_efficiency.ipynb) · [exercise](exercise/07_energy_efficiency.ipynb) | Efficiency as a resource, a conservation supply curve, the value of a saved MWh, savings targets and the EU Energy Efficiency Directive |

## Project P5

[`PROJECT_P5.md`](PROJECT_P5.md): a brownfield expansion model of Croatia with real demand, several
weather years and today's plants, in your own Linopy code and in PyPSA.

## Data

- **Costs:** [PyPSA technology-data](https://github.com/PyPSA/technology-data) v0.16.0, downloaded on
  first use by [`expansion_data.py`](expansion_data.py) and cached in `.cache/` (git-ignored). The data are
  GPL-3.0 and not copied into this MIT-licensed repository, so the first run needs an internet connection.
- **Hourly profiles:** a synthetic year of Croatian demand, solar and wind, built from physics and
  generated locally (`hourly_data()`).

## Setup

`pip install -r requirements.txt` from the repo root ([setup](../README.md#setup)). Answer keys are in
`exercise/solutions/`; open them after you have written your own answers.
