# Purpose: evals that are sometimes red although nothing is broken. How often does a suite fail by pure chance? What do “run it again” and “2 of 3” do to false alarms, and what do they hide?
from math import comb
import numpy as np
print("every case works in … of all runs, all 200 have to pass. Red although nothing is broken:"); [print(f"  {p:7.2%} → {1 - p ** 200:.0%} of all runs red") for p in (.999, .99, .98, .95)]
at_least = lambda k, n, p: sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))
RULES = {"one run": lambda p: p, "red? once more, green counts": lambda p: 1 - (1 - p) ** 2, "2 of 3 must pass": lambda p: at_least(2, 3, p), "4 of 5 must pass": lambda p: at_least(4, 5, p), "3 of 3 must pass": lambda p: p ** 3}
print(f"\n{'a case passes the rule if it really works in':46}" + " | ".join(f"{p:.0%}" for p in (.99, .95, .80, .50, .10))); [print(f"  {n:44}" + " | ".join(f"{f(p):3.0%}" for p in (.99, .95, .80, .50, .10))) for n, f in RULES.items()]
print("\n200 cases: 195 work in 99%, 5 were really damaged (now only 50%). Per run of the suite:"); [print(f"  {n:32} false alarms {195 * (1 - f(.99)):.2f} | damaged ones found {5 * (1 - f(.5)):.1f} of 5 | runs {200 * (1 if n == 'one run' else 1.02 if 'once' in n else int(n.split(' of ')[1][0])):.0f}") for n, f in RULES.items()]
print("\ninstead of asking each case: compare the rate. Before 99% of 200, now 195 at 99% and 5 at 50%:"); r = np.random.default_rng(0); b, a = r.binomial(200, .99, 20000), r.binomial(195, .99, 20000) + r.binomial(5, .5, 20000); print(f"  average falls from {b.mean() / 2:.1f}% to {a.mean() / 2:.1f}%; noticed with a limit of 3 points: {np.mean((b - a) / 200 >= .03):.0%}")
print("\nis this case flaky or broken? before 20 of 20 good, now 3 of 5: by chance if it still works in 95% of cases:", f"{1 - at_least(4, 5, .95):.1%}")
