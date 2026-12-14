# M1.5 · Visualising energy data

Figures that energy analysts read at a glance, and functions that return their data so that tests can
check what the eye cannot.

**Weeks** 1–3 · **Module** [01 · Python for energy modelling](../)

| Notebook | What you learn |
|---|---|
| [`01_visualising_energy_data.ipynb`](01_visualising_energy_data.ipynb) · [exercise](exercise/01_visualising_energy_data.ipynb) | Plot conventions (units, local time, one colour per carrier), seasonal daily profiles, DST-safe heatmaps, load and residual-load duration curves, stacked dispatch with prices, price vs. residual load |

Answer key: `exercise/solutions/`. Figures are not stored in the notebooks, to keep the files small;
run them to see the plots.

All data are **synthetic**: one year built from M1.2–M1.4 and dispatched in the M1.2 network.

Setup: `pip install -r requirements.txt` from the repo root.
