# 01 · Python for energy modelling

From raw energy data to your first PyPSA model, set up as a reproducible project. You get real Croatian
load from ENTSO-E, turn weather into wind and solar output, dispatch a first network, and package it all
in a project that others can run.

**Weeks** 1–3 · **Prerequisites** Python, pandas and Git · **Project** [P1](PROJECT_P1.md) · **Checkpoint** week 3: P1 runs from a clean environment

## Lessons

| Lesson | What you learn |
|---|---|
| [M1.1 Energy time series](06_energy_time_series/) | The ENTSO-E API, time zones and clock changes, validating and cleaning data, MW vs. MWh when resampling |
| [M1.2 Your first PyPSA network](07_pypsa_first_network/) | PyPSA's data model, a one-week dispatch, prices, emissions, and the LP inside |
| [M1.3 Numerics](08_numerics/) | Vectorisation, sparse linear algebra, why power flow is nonlinear, Newton's method (Maths-1.2) |
| [M1.4 From weather to power](09_generation_and_weather/) | Capacity factors, wind power curves, solar position and PV output, real weather from Open-Meteo |
| [M1.5 Visualising energy data](10_energy_visualisation/) | Plot conventions, daily profiles, DST-safe heatmaps, duration curves, stacked dispatch |
| [M1.6 Reproducible projects](11_project_structure/) | Project layout, validated config, physics tests, CLI, data provenance, and a template for P1 |

## Project P1

[`PROJECT_P1.md`](PROJECT_P1.md): Croatian electricity from data to a first dispatch model, built on the M1.6 template.

## Optional refreshers

These folders are general Python and tooling material without energy content. Skip them if you already
work with Python every day.

| Folder | Content |
|---|---|
| [`01_installation_setup/`](01_installation_setup/) | Installing Python, VS Code, Git and Jupyter on Linux, macOS and Windows |
| [`02_bash_jupyter_vscode_colab_intro/`](02_bash_jupyter_vscode_colab_intro/) | The command line, Jupyter, VS Code and Colab |
| [`03_git_github/`](03_git_github/) | Git and GitHub basics |
| [`04_python_practice/`](04_python_practice/) | Python [basics](04_python_practice/01_Python_Basics/), [intermediate](04_python_practice/02_Python_Intermediate/) and [advanced](04_python_practice/03_Python_Advanced/) |
| [`05_pandas_intro/`](05_pandas_intro/) | pandas from first steps to exploratory analysis |

The setup guides also cover PostgreSQL, pgAdmin and Docker; the course does not need them.

## Setup

`pip install -r requirements.txt` from the repo root ([setup](../README.md#setup)). M1.1 downloads real
data with an ENTSO-E token in `.env`; without one, those cells are skipped.
