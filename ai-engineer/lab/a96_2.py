# Purpose: where to put the limit? A gate that compares with the last version: how often does it block a change that's harmless, how often does it let a real one through? Then two holes in it: many small steps downwards, and rare cases that vanish in the average.
import numpy as np
r = np.random.default_rng(0)
def blocked(n, change, drop, runs=20000, flip=.06): m = max(flip, abs(change)); x = r.multinomial(n, [(m - change) / 2, (m + change) / 2, 1 - m], runs); return np.mean((x[:, 1] - x[:, 0]) / n < -drop - 1e-9)          # same cases before and after, 6% differ anyway
print("blocks a version that really is … (limit: 3 points worse than the last one)\ncases | unchanged | 3 points worse | 5 points worse | 10 points worse"); [print(f"{n:5} | " + " | ".join(f"{blocked(n, c, .03):{w}.0%}" for c, w in ((0, 9), (-.03, 14), (-.05, 14), (-.10, 15)))) for n in (30, 60, 200, 1000)]
print("\n200 cases, different limits:        unchanged | 5 points worse"); [print(f"  blocked from {d * 100:.0f} points loss upwards  {blocked(200, 0, d - .001):8.0%} | {blocked(200, -.05, d - .001):.0%}") for d in (.01, .02, .03, .05)]
print("\nevery release costs 1 point. 200 cases, limit 3 points:")
for fixed in (False, True):
    passed = np.zeros(4000, int); alive = np.ones(4000, bool)
    for k in range(1, 21): x = r.multinomial(200, [.035, .025, .94], 4000) if not fixed else r.multinomial(200, [max(.03, k * .01) / 2 + k * .005 + .015, max(.03, k * .01) / 2 - k * .005 + .015, 1 - max(.03, k * .01) - .03], 4000); alive &= (x[:, 1] - x[:, 0]) / 200 >= -.03 - 1e-9; passed += alive
    print(f"  compared with {'a fixed version from January' if fixed else 'the version before':30} → stopped after {np.median(passed) + 1:.0f} releases (median), by then {np.median(passed) + 1:.0f} points lost")
print("\nrare but bad: 1,000 cases, 10 of them about safety. A change ruins 8 of these 10:"); a = .82 * 990 + 10; b = .82 * 990 + 2; print(f"  average {a / 1000:.1%} → {b / 1000:.1%}: goes through at every limit\n  rule “these 10 never fail”: 8 alarms")
