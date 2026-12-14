# 02 · Electricity markets

How electricity prices are made: clearing a day-ahead market, why prices move hour by hour, and how
Europe couples its national markets. Market prices turn out to be the duals of an optimisation problem,
so this module builds directly on Maths-2.

**Weeks** 4–5 · **Prerequisites** [M1.2](../01_python_for_energy_modelling/07_pypsa_first_network/) (dispatch in PyPSA), [Maths-2](../00_foundations/09_maths2_lp_geometry_duality.ipynb) (LP duality) · **Project** [P2](PROJECT_P2.md)

## Lessons

| Lesson | What you learn |
|---|---|
| [M2.1 Market clearing](01_market_clearing/) | Order books, supply and demand curves, uniform-price clearing, welfare maximisation and its dual, surplus, demand bids in PyPSA |
| [M2.2 Price formation](02_price_formation/) | A year cleared hour by hour, the merit-order effect, capture prices and cannibalisation, negative prices, carbon prices and fuel switching |
| [M2.3 European market design](03_european_market_design/) | The market timeline, Croatia's coupled borders, market coupling as one LP, congestion income, flow-based coupling, real HR/SI/HU prices |

## Project P2

[`PROJECT_P2.md`](PROJECT_P2.md): a zonal PyPSA model of Croatia and its neighbours, compared with real
ENTSO-E day-ahead prices.

## Setup

`pip install -r requirements.txt` from the repo root ([setup](../README.md#setup)). M2.3 downloads real
prices with an ENTSO-E token in `.env`; without one, those cells are skipped.
