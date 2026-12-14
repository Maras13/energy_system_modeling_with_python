# M1.6 · Reproducible energy modelling projects

How to turn notebooks into a project someone else can run and trust, with a working template to start P1 from.

**Weeks** 1–3 · **Module** [01 · Python for energy modelling](../)

| Item | What it is |
|---|---|
| [`01_reproducible_projects.ipynb`](01_reproducible_projects.ipynb) · [exercise](exercise/01_reproducible_projects.ipynb) | Project layout, every number in a validated YAML config, tests that check physics and economics, mutation testing, a command-line entry point, environments, secrets and data provenance |
| [`template/`](template/) | A working project: the package `hr_energy`, 14 tests, config, data provenance and a README skeleton. **Copy it to start [P1](../PROJECT_P1.md).** |

In the exercise you add scenario tooling to the template and write an `audit_project` checker to run on
your P1 repository. Answer key: `exercise/solutions/`.

## Using the template

```bash
cp -r template ~/projects/hr-energy && cd ~/projects/hr-energy && git init
pip install -e ".[dev]"          # or: conda env create -f environment.yml
pytest                           # 14 tests, all must pass
python -m hr_energy --config config/config.yaml --out results/
```
