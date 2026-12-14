# 06 · Energy forecasting

Every model so far took demand, wind and solar as known. Real operation runs on forecasts: the day-ahead
market closes at noon, so tomorrow must be predicted today. This module builds those forecasts, from
honest baselines to machine learning and probabilistic forecasts, and asks what their errors cost.

**Weeks** 10–11, after Module 03 · **Prerequisites** Modules 01–03 · **Ends with** [Assessment 1](../assessments/) in week 11

## Lessons

| Lesson | What you learn |
|---|---|
| [1 · Forecasting basics](01_forecasting_basics.ipynb) · [exercise](exercise/01_forecasting_basics.ipynb) | Splitting in time, what is known at noon, baselines, MAE, RMSE, MAPE and MASE, the TSO's forecast as a benchmark |
| [2 · Statistical models](02_statistical_models.ipynb) · [exercise](exercise/02_statistical_models.ipynb) | Regression on calendar and temperature, residual diagnostics, error correction by lead time, SARIMA |
| [3 · Machine learning](03_machine_learning.ipynb) · [exercise](exercise/03_machine_learning.ipynb) | Gradient boosting with honest lag features, leakage through features, time-ordered validation, ensembles |
| [4 · Probabilistic forecasts](04_probabilistic_forecasts.ipynb) · [exercise](exercise/04_probabilistic_forecasts.ipynb) | Prediction intervals, calibration, quantile boosting and conformal calibration, the pinball loss, solar uncertainty |
| [5 · Forecasts in operations](05_forecasts_in_operations.ipynb) · [exercise](exercise/05_forecasts_in_operations.ipynb) | Imbalance costs, the newsvendor rule, a merit-order price forecast, what price forecasts are worth to a battery |

## Data

The lessons use synthetic, Croatia-sized data from [`forecast_data.py`](forecast_data.py): demand driven by
temperature, with Croatian public holidays, so that every method can be checked against how the data
were made. Lesson 1 also compares with real ENTSO-E data, using your token in `.env`; without one, those
cells are skipped.

## Setup

`pip install -r requirements.txt` from the repo root ([setup](../README.md#setup)); it includes
`statsmodels` and `scikit-learn`. Answer keys are in `exercise/solutions/`; open them after you have
written your own answers.
