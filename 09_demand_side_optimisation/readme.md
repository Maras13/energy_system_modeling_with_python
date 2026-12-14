# 09 · Demand-side energy optimisation

Most of the energy people use is heat, and most savings happen where energy is used: in buildings,
factories and data centres. This module moves from the power system to a single site. You learn the
physics of heat, how an energy audit finds savings, how to optimise a building's or a factory's energy,
and how to judge an investment and fit it into energy management and EU policy.

**Weeks** 19–22 (once the module is complete; see the [course map](../README.md#course-map)) · **Prerequisites** EE-1, Module 03 (LP and MILP in Linopy) and Module 05 lesson 1 (investment economics)

## Lessons

| Lesson | What you learn | Status |
|---|---|---|
| [1 · Thermodynamics for energy work](01_thermodynamics_for_energy.ipynb) · [exercise](exercise/01_thermodynamics_for_energy.ipynb) | Energy and power units, energy balances, heat stored in water, U-values and degree days, the Carnot limit, heat pump COP hour by hour, exergy | ready |
| [2 · Energy audits, baselines and savings](02_energy_audits_baselines.ipynb) · [exercise](exercise/02_energy_audits_baselines.ipynb) | Audit levels and ISO 50001, a school's smart-meter load profile and base load, a weather-corrected baseline with R², CV(RMSE) and NMBE, normalised EnPIs, savings measured with IPMVP Option C against the known true savings | ready |
| [3 · Buildings: heating, cooling and smart control](03_buildings_heating_cooling.ipynb) · [exercise](exercise/03_buildings_heating_cooling.ipynb) | The heat balance of a house, thermal mass as an RC model, a year of heating and cooling, design heat load, heat pump electricity on a two-rate tariff, smart pre-heating as an LP checked against a thermostat, the dual as the cost of comfort | ready |
| [4 · Industry: motors, pumps, compressed air, steam and waste heat](04_industry_motors_air_heat.ipynb) · [exercise](exercise/04_industry_motors_air_heat.ipynb) | Motor life-cycle cost and EU efficiency classes, pump and system curves, throttling versus variable-speed drives and the affinity laws, compressed-air leaks and pressure from an hourly meter, the cost of steam and condensate return, pinch analysis by the problem table and as an LP | ready |
| [5 · On-site optimisation: solar, battery, heat pump and hot-water tank](05_onsite_optimisation.ipynb) · [exercise](exercise/05_onsite_optimisation.ipynb) | One house's PV, battery, heat pumps and hot-water tank against a two-rate tariff, written as an LP in Linopy and rebuilt in PyPSA with identical results; self-consumption and self-sufficiency; a year in three scenarios; battery wear as a cost; peak charges, export prices and forecasts in the exercise | ready |
| [6 · Data centres: PUE, cooling, water and waste heat](06_data_centres.ipynb) · [exercise](exercise/06_data_centres.ipynb) | PUE, WUE, ERF and REF and the EU reporting rules, an hourly model of a 1 MW data centre with UPS, fans, chillers and free cooling, warmer cooling water, the water cost of evaporative cooling, waste heat sold to district heating with a heat pump and a store as an LP | ready |
| [7 · Site investment appraisal](07_investment_appraisal.ipynb) · [exercise](exercise/07_investment_appraisal.ipynb) | Real and nominal money, NPV, IRR, payback and when each misleads; a factory's bill as an LP with a monthly peak charge; a 500 kWp PV plant and a battery appraised; multiple IRRs and scale; a tornado chart and break-even values; choosing a portfolio of measures under a budget as a knapsack MILP | ready |
| [8 · Energy management and policy](08_energy_management_policy.ipynb) · [exercise](exercise/08_energy_management_policy.ipynb) | ISO 50001 and the plan–do–check–act cycle, an energy review of the factory with its significant energy uses, the recast EU Energy Efficiency Directive and the new Croatian Energy Efficiency Act (audits, certified energy management, data centres, public bodies), RED III and the EPBD in brief, an action plan with primary energy and CO₂; monitoring alarms, abatement costs, public renovation and a four-year plan as a MILP in the exercise | ready |

## Data

[`site_data.py`](site_data.py) provides the hourly outdoor temperature (the course's synthetic Croatian
temperature from the forecasting module, 2023–2025), physical constants, and synthetic data for the
lessons: the smart meters of a 5,000 m² school with an efficiency measure installed in February 2025
(`school_meters()`); a house with its weather, sunlight, day-ahead price and two-rate tariff (`HOUSE`,
`house_weather()`, `two_rate_tariff()`), and its loads and rooftop solar (`house_loads()`); a food factory's
compressor meter and process streams (`compressor_meter()`, `STREAMS`), its whole electricity load with a
business tariff (`factory_load()`, `BUSINESS_TARIFF`) and its gas use (`factory_gas()`); and a 1 MW data
centre with a district heating network next door (`datacentre_data()`). Because the data are generated, the
lessons can compare every method with the true answer. Everything runs offline.

## Setup

`pip install -r requirements.txt` from the repo root ([setup](../README.md#setup)). Answer keys are in
`exercise/solutions/`; open them after you have written your own answers.
