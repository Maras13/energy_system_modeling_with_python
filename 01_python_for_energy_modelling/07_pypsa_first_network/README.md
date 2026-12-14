# M1.2 · Your first PyPSA network

Your first model: a stylised Croatian power system dispatched for one week in PyPSA, and the linear
program PyPSA builds underneath it.

**Weeks** 1–3 · **Module** [01 · Python for energy modelling](../)

| Notebook | What you learn |
|---|---|
| [`01_pypsa_first_network.ipynb`](01_pypsa_first_network.ipynb) · [exercise](exercise/01_pypsa_first_network.ipynb) | PyPSA's data model (snapshots, buses, carriers, loads, generators), static vs. time-varying data, a one-week dispatch, prices checked against the merit order, emissions, and the LP inside (`n.model`) |

Answer key: `exercise/solutions/`, after you have written your own answers.

## Data

The system is **stylised**: round capacities and costs inspired by the Croatian mix, with synthetic load,
wind and solar. Exercise task 7 swaps in real Croatian load from ENTSO-E (token needed, see
[M1.1](../06_energy_time_series/)); real wind and solar follow in M1.4.

Setup: `pip install -r requirements.txt` from the repo root.
