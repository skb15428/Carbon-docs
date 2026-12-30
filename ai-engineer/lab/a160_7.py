# Purpose: 20,000 questions a day sounds like a lot. How many is that per second, how many at the same time, how many tokens per minute, and where does it break first on the day of the great sale?
from math import exp, factorial
def load(day, peak=4, seconds=2.2, tin=2700, tout=180): rps = day / 86400 * peak; return dict(rps=rps, at_once=rps * seconds, tpm=rps * 60 * (tin + tout))
def wait(a, c): t = a ** c / factorial(c) * c / (c - a) if c > a else None; return None if t is None else t / (sum(a ** k / factorial(k) for k in range(c)) + t)          # chance that somebody has to queue (Erlang C)
LIMITS = {"provider, tokens a minute": 2_000_000, "search, questions a second": 200, "old order system, a second": 5}
if __name__ == "__main__":
    for n, d in (("today", 20_000), ("in two years", 100_000), ("great sale", 400_000)):
        L = load(d); use = {"provider, tokens a minute": L["tpm"], "search, questions a second": L["rps"], "old order system, a second": L["rps"] * .7}; first = max(use, key=lambda k: use[k] / LIMITS[k])
        print(f"{n:13} {d:7,} a day → {L['rps']:5.1f} a second at the peak, {L['at_once']:5.1f} at once, {L['tpm'] / 1e6:.2f} million tokens a minute\n{'':14}tightest: {first} at {use[first] / LIMITS[first]:.0%}" + ("   ← breaks" if use[first] > LIMITS[first] else ""))
    print("\nso the model isn't the first to fall over, the old order system is: keep answers for 60 seconds, a queue in front of it, “status in a minute” instead of an error"); a = load(400_000)["rps"] * .7 * .25; print(f"\nold system with 8 connections, 0.25 s each, great sale: {a:.1f} busy on average, somebody waits in {wait(a, 8):.0%}; with a 70% hit rate in the cache {a * .3:.1f} busy, {wait(a * .3, 8):.1%}")
