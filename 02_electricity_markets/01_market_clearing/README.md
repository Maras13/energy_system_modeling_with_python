# M2.1 · Market clearing

How a day-ahead market finds its price: walking the supply and demand curves, then the same result as an
optimisation problem whose dual is the price.

**Weeks** 4–5 · **Module** [02 · Electricity markets](../)

| Notebook | What you learn |
|---|---|
| [`01_market_clearing.ipynb`](01_market_clearing.ipynb) · [exercise](exercise/01_market_clearing.ipynb) | A day-ahead order book, aggregate supply and demand curves, uniform-price clearing, which order sets the price, clearing as a welfare-maximisation LP, consumer and producer surplus, demand bids in PyPSA (and a sign trap) |

In the exercise you complete the clearing algorithm, check the LP dual against it, and preview the
merit-order effect: 800 MW of extra wind cuts the price from 110 to 12 €/MWh. Answer key: `exercise/solutions/`.

All order books are **synthetic**, sized like Croatia's market. Real prices follow in M2.3.

Setup: `pip install -r requirements.txt` from the repo root.
