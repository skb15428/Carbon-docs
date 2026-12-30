# Purpose: before 40 days are spent on building: one person plays the machine for three days, 60 real questions, with only the tool that a model would have. How sure are we afterwards, and what's this test worth in rupees?
import numpy as np
BUILD, TEST, WIN, NEED = 480_000, 36_000, 1_500_000, .60          # ₹; worth it if at least 60% can be solved this way
def sure(k, n, need=NEED, m=200_000, seed=0): return (np.random.default_rng(seed).beta(k + 1, n - k + 1, m) > need).mean()          # how likely the true share is over 60%, after k of n
def world(m=200_000, seed=1): return np.random.default_rng(seed).beta(4, 3.2, m)          # what ideas like this usually manage: from 20 to 90%, on average 56
def policy(n=60, seed=2): p = world(); r = np.random.default_rng(seed); k = r.binomial(n, p); go = np.array([sure(i, n, m=4000) for i in range(n + 1)])[k] > .5; gain = np.where(p > NEED, WIN, 0) - BUILD; return gain.mean(), (go * gain - TEST).mean(), go.mean(), (gain[go] > 0).mean()
if __name__ == "__main__":
    print("solved in the test | how likely over 60%?"); [print(f"{k:3} of 60          | {sure(k, 60):.0%}") for k in (28, 34, 38, 42, 48)]
    a, b, go, hit = policy(); print(f"\nbuild straight away:      on average {a / 1e5:+.1f} lakh ₹, right in {(world() > NEED).mean():.0%} of the cases\nfirst three days' test:   on average {b / 1e5:+.1f} lakh ₹; {go:.0%} get built, and of those {hit:.0%} are right")
    print(f"\nthe test costs ₹{TEST:,} and is worth ₹{(b - a + TEST) / 1e5:.1f} lakh: most of it by what you DON'T build")
