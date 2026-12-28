# Purpose: an A/B test done right. How many users do you need? And the most frequent mistake: users are drawn, but messages are counted. Shown with an A/A test, where both groups get the same version.
import numpy as np
from math import ceil, erf, sqrt
r = np.random.default_rng(0)
def need(p, better, z=1.96 + .84): q = p + better; return ceil(z * z * (p * (1 - p) + q * (1 - q)) / better ** 2)          # per group; 5% false alarms, 80% chance to see the difference
print("resolved today: 70%. Users per group needed to see an improvement of … points"); [print(f"  {d:4.1f} points: {need(.7, d / 100):8,}  → with 2,000 users a day {2 * need(.7, d / 100) / 2000:5.1f} days") for d in (10, 5, 3, 2, 1, .5)]
def aa(users, runs=2000, spread=.18, heavy=True):          # everybody has their own success rate and writes a different number of messages
    a, b = .7 * (1 / spread ** 2 * .21 - 1), .3 * (1 / spread ** 2 * .21 - 1); wrong = [0, 0]
    for _ in range(runs):
        p = r.beta(a, b, 2 * users); m = np.maximum(1, r.geometric(1 / 8, 2 * users)) if heavy else np.ones(2 * users, int); k = r.binomial(m, p); g = np.arange(2 * users) < users
        pa, pb = k[g].sum() / m[g].sum(), k[~g].sum() / m[~g].sum(); s = sqrt(pa * (1 - pa) / m[g].sum() + pb * (1 - pb) / m[~g].sum()); wrong[0] += abs(pa - pb) > 1.96 * s
        rate = k / m; s = sqrt(rate[g].var() / users + rate[~g].var() / users); wrong[1] += abs(rate[g].mean() - rate[~g].mean()) > 1.96 * s
    return [w / runs for w in wrong]
print("\nA/A test: both groups get the SAME version, 500 users each. “Significant difference” (should be 5%):"); w = aa(500); print(f"  counted by message: {w[0]:.0%}\n  counted by user:    {w[1]:.0%}")
def novelty(days): return .70 + .06 * np.exp(-np.arange(days) / 3)
print("\nnovelty: the new version is no better, but people try it out at first. Resolved, new minus old:"); n = novelty(21) - .70; print(f"  day 1–3: {n[:3].mean() * 100:+.1f} points, week 1: {n[:7].mean() * 100:+.1f}, week 3: {n[14:].mean() * 100:+.1f}")
print("\nis the split right? 50:50 planned, 10,300 to 9,700 seen: by chance", f"{1 - erf(abs(10300 - 10000) / sqrt(20000 * .25) / sqrt(2)):.5%}", "→ something is wrong with the assignment, throw the result away")
