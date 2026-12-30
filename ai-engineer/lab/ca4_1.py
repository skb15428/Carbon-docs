# Purpose: where do the pages come from? Rent a search interface, or crawl yourself? And if you crawl: which of a million pages do you visit how often, so that what's shown is fresh? Two plans with the same number of visits.
import numpy as np
def rent(q, price=.09, calls=2): return q * 30 * calls * price          # ₹ a month: $1 per 1,000 calls (December 2026, cheapest tier; dearer ones $5)
def own(pages, visits, fixed=60e5): return fixed + pages * 60_000 * 2 / 1e12 * 2300 * 30 / 30 + visits * 30 * .0012          # team and servers, storage, visits
def fresh(rate, visits): return np.where(visits > 0, visits / rate * (1 - np.exp(-rate / np.maximum(visits, 1e-9))), 0)          # share of the time in which our copy is up to date
if __name__ == "__main__":
    print("questions a day | rent: ₹ lakh a month | own, 2 billion pages"); [print(f"{q:15,} | {rent(q) / 1e5:20.1f} | {own(2e9, 60e6) / 1e5:.0f}") for q in (10_000, 100_000, 1_000_000, 10_000_000)]
    r = np.random.default_rng(0); n = 100_000; change = np.exp(r.normal(-3, 2.2, n)); want = 1 / (np.arange(n) + 10) ** .9; want = r.permutation(want); want /= want.sum(); B = n / 5          # changes per day; how often it's asked for; visits per day
    even = np.full(n, B / n); w = np.sqrt(change * want); smart = w / w.sum() * B; smart = np.minimum(smart, 24); print(f"\n100,000 pages, 20,000 visits a day\nevery page every 5 days:             {(want * fresh(change, even)).sum():.0%} of what's shown is up to date\nmore often if asked for and changing: {(want * fresh(change, smart)).sum():.0%}")
