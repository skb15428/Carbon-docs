# Purpose: pay per token or reserve capacity? A day's load with peaks, a price per token against a price per hour. How much do you reserve so that it's cheapest, if everything above that goes over to pay per token?
import numpy as np
def day(seed=0):          # tokens per minute (converted into read ones), quiet at night, two peaks, a bit of chance
    r = np.random.default_rng(seed); h = np.arange(1440) / 60; return (60_000 + 340_000 * np.exp(-((h - 11) / 2.2) ** 2) + 260_000 * np.exp(-((h - 19.5) / 1.8) ** 2)) * r.lognormal(0, .12, 1440)
def cost(load, units, per_unit=25_000, hour=90., token=80e-6):          # one unit: 25,000 tokens a minute, ₹90 an hour ($1), whether it's used or not; everything above that at ₹80 per million
    cap = units * per_unit; return units * hour * 24, np.maximum(0, load - cap).sum() * token, np.minimum(load, cap).sum() / max(1, cap * 1440)
if __name__ == "__main__":
    L = day(); print(f"a day: {L.sum() / 1e6:,.0f} million tokens, quiet {L.min() / 1000:,.0f}, average {L.mean() / 1000:,.0f}, peak {L.max() / 1000:,.0f} thousand a minute\nunits reserved | used | ₹ reserved | ₹ per token on top | together")
    for u in (0, 2, 4, 6, 8, 12, 20): a, b, use = cost(L, u); print(f"{u:14} | {use if u else 0:4.0%} | {a:10,.0f} | {b:18,.0f} | {a + b:,.0f}")
    best = min(range(25), key=lambda u: sum(cost(L, u)[:2])); s = 1 - sum(cost(L, best)[:2]) / sum(cost(L, 0)[:2]); print(f"\ncheapest: {best} units, {s:.0%} less than without; a unit is worth it from {90 / (25_000 * 60 * 80e-6):.0%} use on\nwith a year's contract (−40%): {min(range(25), key=lambda u: sum(cost(L, u, hour=54.)[:2]))} units, from {54 / (25_000 * 60 * 80e-6):.0%} on")
