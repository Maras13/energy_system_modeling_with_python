
<img width="602" height="1120" alt="Screenshot 2026-04-17 at 15 56 22" src="https://github.com/user-attachments/assets/67f4f85f-1231-4628-9b9b-a257fe728f6e" />



<img width="612" height="986" alt="Screenshot 2026-04-17 at 15 56 40" src="https://github.com/user-attachments/assets/bcd24c50-fd24-4e68-b76f-e05623c01c6e" />

<img width="603" height="820" alt="Screenshot 2026-04-17 at 15 57 00" src="https://github.com/user-attachments/assets/840cefab-fb8a-4393-9f5e-7580fa9f5af0" />






<img width="615" height="918" alt="Screenshot 2026-04-17 at 15 57 46" src="https://github.com/user-attachments/assets/7299d88c-ba85-4dae-95d8-42d69cbb386a" />



<img width="608" height="936" alt="Screenshot 2026-04-17 at 15 58 17" src="https://github.com/user-attachments/assets/c1c49547-1605-4a89-8c05-2f4e21268a25" />



<img width="622" height="703" alt="Screenshot 2026-04-17 at 15 58 40" src="https://github.com/user-attachments/assets/2928f8ba-d862-4989-9d6b-e325c21556d0" />

## How to use this module

Weeks 16–18 of the course plan: expansion planning. Prerequisites: Module 03 (LP in Linopy, duals, PyPSA
dispatch) and Module 04 (networks, nodal prices, N-1). Setup: `pip install -r requirements.txt` from the repo
root. The cost data come from [PyPSA's technology-data](https://github.com/PyPSA/technology-data), release
v0.16.0: `expansion_data.py` downloads the table on first use and caches it in `.cache/` (git-ignored). The
data are published under GPL-3.0 and are not copied into this MIT-licensed repository, so the first run needs
an internet connection. From lesson 2 on, `hourly_data()` adds a year of hourly demand (the forecasting
module's synthetic Croatian demand), solar (pvlib, Split) and wind profiles; they are synthetic, built from
physics, and generated locally.

| Lesson | Topic | Status |
|---|---|---|
| `01_investment_economics` | NPV, annuities and the capital recovery factor, WACC and why it hits capital-intensive technologies hardest, LCOE from technology-data — and what LCOE leaves out, screening curves and break-even hours; in the exercise, real against nominal rates, parts with different lifetimes, the CO₂ price that makes nuclear competitive, an optimal mix by hand checked by brute force, and what a battery must earn | ready |
| `02_capacity_expansion` | Investment and a year of hourly dispatch in one LP: own Linopy model checked against lesson 1's screening curves and against PyPSA, prices and the zero-profit condition, market value and value factors; in the exercise, the hours that size firm capacity, missing money under a price cap, how coarse time steps may be, existing plants (brownfield), and the CO₂ price that brings nuclear into a system with wind and solar | ready |
| `03_storage_power_to_x` | Storage in the expansion LP: charging power, discharging power and energy sized separately, a cyclic state of charge; battery and hydrogen costs from technology-data and storage screening curves; own Linopy model against PyPSA (`Store` with two `Link`s and an extra constraint); storage's zero profit and the value of stored energy; batteries in a system with gas, seasonal hydrogen in a fossil-free one, and why the geology (salt cavern or steel tank) decides; in the exercise, the operating rule of a store, hydrogen turbines against fuel cells, what storage does to emissions and curtailment, industrial hydrogen (Power-to-X) against hydrogen from natural gas — and how clean it is — and nuclear against hydrogen for the winter | ready |
| `04_transmission_expansion` | Plants and lines in one LP on Module 04's five-bus Croatian network: line costs per MW and km from technology-data, a copper plate against today's grid, grid expansion with Kirchhoff's voltage law against a transport model, own model = PyPSA's extendable `Line`s (and the constant for existing lines), congestion rent that pays for each line only without KVL, and PyPSA's iterative update of reactances; in the exercise, which lines are worth reinforcing, how reinforcement changes the paths, underground cables, a battery against a line, and your own reactance iteration | ready |
| `05_co2_targets_multi_period` | A CO₂ cap in the expansion LP and its dual as a CO₂ price (cap and price give the same plan), a marginal abatement cost curve and why the last tonnes cost so much; investment over 2030, 2040 and 2050 with discounting, vintages and lifetimes, costs that fall and a falling cap; perfect foresight against myopic planning; own model = PyPSA's multi-period optimisation (and how PyPSA counts a period's cap); in the exercise, what the model counts of an investment, who pays under a cap, a carbon budget and Hotelling's rule, whether each vintage earns its cost, and what happens if costs do not fall | ready |
| `06_scenarios_adequacy` | Four futures for 2030 (reference, gas crisis, climate push, electrification): a plan for each, every plan in every future, a cost and a regret matrix; a two-stage stochastic model, the expected value of perfect information and the value of the stochastic solution; own model = PyPSA's scenarios; adequacy with LOLE and EENS, the reliability an LP chooses (LOLE = CONE / (VoLL − c), ACER's formula for the reliability standard), storage that sets the scarcity price, and why one weather year is not enough; in the exercise, a reliability standard by hand, how much the probabilities matter, a plan for three weather years, the value of building late, and expected cost against the worst case (CVaR) | ready |
| `07_energy_efficiency` | Efficiency as a resource in the expansion LP: demand rebuilt bottom-up from its end uses (base, heating and cooling degree-hours), a conservation supply curve of LED lighting, motors, air conditioning and heat pumps costed from technology-data, savings that compete with supply on equal terms (energy efficiency first), the value of a saved MWh read from the prices and the KKT conditions that decide adoption, own model = PyPSA (measures as must-run generators), and a savings target whose dual is its price, set against the EU's Energy Efficiency Directive; in the exercise, a heat pump's cost per MWh saved by hand, the average-price rule against the optimum, the efficiency gap at households' discount rates, the price curve of a target, and electrifying gas heating: less final energy, more electricity | ready |
| [`PROJECT_P5.md`](PROJECT_P5.md) | Portfolio project P5: a brownfield expansion model of Croatia with real demand, several weather years and today's plants, in your own Linopy code and in PyPSA; one question from three (a robust 2030 plan under uncertainty, the path to 2050 under a falling CO₂ cap, or grid against storage for southern solar), with zero profit, accounting and out-of-sample adequacy checks | ready |

Each lesson: lecture notebook in this folder, exercises in `exercise/`, answer key in
`exercise/solutions/` (submit your own answers before opening it).
