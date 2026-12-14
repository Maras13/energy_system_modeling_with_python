# 08 · Final project

Portfolio project **P6**: one question about Croatia and its neighbours, answered with the whole chain of
the course: data → market → dispatch → AC feasibility → expansion under uncertainty.

**Weeks** 22–24 (about 120 hours) · **Proposal due** week 19, with [Assessment 2](../assessments/) · **Checkpoint** week 24: reviewed to consultancy or research standard

| File | What it is |
|---|---|
| [`01_project_management.ipynb`](01_project_management.ipynb) · [exercise](exercise/01_project_management.ipynb) | **Week 19, before your proposal.** Running an optimisation study: the six phases, scoping a question, the critical path (by hand and as an LP), the chance of finishing on time, risks and fallbacks, run IDs, status updates |
| [`PROJECT_P6.md`](PROJECT_P6.md) | The brief: questions, proposal, required components, traps, a three-week plan and how P6 is assessed |
| [`p6_starter.ipynb`](p6_starter.ipynb) | The whole chain once on the course's synthetic five-bus network: data, expansion with N-1 over several weather years, adequacy in held-out years, market and redispatch, an AC power flow, and all checks in one table. Runs in about a minute and a half |

## How to start

1. Copy your P5 repository.
2. Move the starter's stages into `src/`, one at a time.
3. Replace each stage with the real thing: real data, your network, your question.

The starter reuses [`07_advanced_optimization/optimization_data.py`](../07_advanced_optimization/optimization_data.py).
Setup: `pip install -r requirements.txt` from the repo root ([setup](../README.md#setup)).
