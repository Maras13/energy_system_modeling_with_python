# M1.1 · Energy time series

Real energy data are messy: gaps, duplicates, clock changes and mixed units. This lesson downloads
Croatian load from the ENTSO-E Transparency Platform and builds the checks that every later model relies on.

**Weeks** 1–3 · **Module** [01 · Python for energy modelling](../)

| Notebook | What you learn |
|---|---|
| [`01_entsoe_data_and_validation.ipynb`](01_entsoe_data_and_validation.ipynb) | The ENTSO-E API and your security token, Croatian load with `entsoe-py`, time zones and DST, validation checks, resampling MW vs. MWh |

This lesson has no separate exercise; P1 asks you to validate and clean real data with the checks you write here.

## Data

- **Teaching sample:** synthetic, shaped like ENTSO-E data, with planted defects for you to find.
- **Real data:** ENTSO-E Transparency Platform, with your own token in a `.env` file at the top of the repo
  (`ENTSOE_API_KEY=...`, git-ignored). Without a token, the download cells are skipped.

Setup: `pip install -r requirements.txt` from the repo root.
