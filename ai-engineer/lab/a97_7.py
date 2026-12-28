# Purpose: offline says yes, online says no. Three causes, calculated: the test set has another mix than reality, the test set is too small for the difference, and the judge likes something customers don't. How often does the offline result point in the right direction at all?
import numpy as np
from evalset import ITEMS, VERSIONS, run
r = np.random.default_rng(0)
def points(n, noise_flip=.10, runs=20000):          # true improvements of real changes: mostly small
    d = r.normal(.005, .025, runs); m = np.maximum(noise_flip, np.abs(d) + .01); x = r.multinomial(n, np.c_[(m - d) / 2, (m + d) / 2, 1 - m]); return d, (x[:, 1] - x[:, 0]) / n
if __name__ == "__main__":
    REAL = {"everyday": .35, "table": .30, "code and number": .08, "two sources": .15, "should refuse": .12}; R = {v: run(v) for v in VERSIONS}; kinds = [k for k in REAL if any(x["kind"] == k for x in ITEMS)]; assert set(kinds) == {x["kind"] for x in ITEMS}
    test = {v: np.mean([x["ok"] for x in X]) for v, X in R.items()}; real = {v: sum(REAL[k] * np.mean([x["ok"] for x in X if x["kind"] == k]) for k in kinds) for v, X in R.items()}
    share = lambda k: np.mean([x["kind"] == k for x in ITEMS]); print("share in the test set / in reality: " + ", ".join(f"{k} {share(k):.0%}/{REAL[k]:.0%}" for k in kinds)); print(f"\n{'':34} test set | mix as in reality"); [print(f"{v:34} {test[v]:8.0%} | {real[v]:.0%}") for v in VERSIONS]
    N = list(VERSIONS); print(f"v3 against v6: {(test[N[2]] - test[N[5]]) * 100:+.0f} points in the test set, {(real[N[2]] - real[N[5]]) * 100:+.0f} with the real mix; order {' '.join(v[:2] for v in sorted(test, key=test.get, reverse=True))} becomes {' '.join(v[:2] for v in sorted(real, key=real.get, reverse=True))}")
    print("\ntrue improvements are mostly small (± 2.5 points). Cases offline | points the right way | … if offline shows at least +3"); 
    for n in (60, 200, 1000, 5000): d, o = points(n); print(f"{n:12} | {np.mean((o > 0) == (d > 0)):19.0%} | {np.mean(d[o >= .03] > 0):.0%}")
    d, o = points(200); big = o >= .05; print(f"\n200 cases, offline shows +5 or more: on average {o[big].mean() * 100:+.1f} offline, really {d[big].mean() * 100:+.1f} points: the winner always looks better than it is")
    length = r.normal(0, 1, 5000); true = r.normal(0, 1, 5000) - .5 * length; judge = .5 * true + 1. * length + r.normal(0, .5, 5000); print(f"\na judge that loves length, customers who don't: agreement (correlation) of offline and online {np.corrcoef(judge, true)[0, 1]:+.2f}; with the length calculated out {np.corrcoef(judge - np.polyval(np.polyfit(length, judge, 1), length), true - np.polyval(np.polyfit(length, true, 1), length))[0, 1]:+.2f}")
