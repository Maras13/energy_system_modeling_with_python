# M2.3 · European market design

How Europe's markets fit together in time and space, with Croatia's borders as the example, ending with
real day-ahead prices for Croatia, Slovenia and Hungary.

**Weeks** 4–5 · **Module** [02 · Electricity markets](../)

| Notebook | What you learn |
|---|---|
| [`03_european_market_design.ipynb`](03_european_market_design.ipynb) · [exercise](exercise/03_european_market_design.ipynb) | The market timeline (forward, day-ahead with 15-minute units since October 2025, intraday, balancing), Croatia's coupled borders, three-zone market coupling as one LP checked against PyPSA, congestion income, loop flows and flow-based coupling, real prices from ENTSO-E |

In the exercise you build the coupling LP, value each border's capacity and show who gains and who loses
when markets are coupled. Answer key: `exercise/solutions/`.

## Data

The coupling model is synthetic. Real HR, SI and HU prices come from the ENTSO-E Transparency Platform
with your token in `.env` (see [M1.1](../../01_python_for_energy_modelling/06_energy_time_series/));
without one, those cells are skipped. Market facts (SDAC, CROPEX) are cited in the notebook.

Setup: `pip install -r requirements.txt` from the repo root.
