# M1.3 · NumPy and SciPy for energy numerics

The numerical tools behind power system models: fast array maths over hours and assets, sparse matrices
for networks, and Newton's method for the nonlinear equations of power flow.

**Weeks** 1–3 · **Module** [01 · Python for energy modelling](../) · Covers **Maths-1.2** of the [foundations](../../00_foundations/)

| Notebook | What you learn |
|---|---|
| [`01_numpy_scipy_newton.ipynb`](01_numpy_scipy_newton.ipynb) · [exercise](exercise/01_numpy_scipy_newton.ipynb) | Vectorisation and broadcasting, sparse linear algebra, why constant-power loads make network equations nonlinear (two solutions, voltage collapse), Newton's method in one and many dimensions |

In the exercise you write a reusable `newton()` and `newton_system()`, check a Jacobian numerically and
solve a 10-bus radial feeder, the direct precursor of AC power flow in Module 04. Answer key:
`exercise/solutions/`.

The availability data are synthetic. Setup: `pip install -r requirements.txt` from the repo root.
