# Purpose: how much does a score wobble although nothing has changed? A system that is right in exactly 80% of cases is tested again and again with fresh questions. Then: how often do two IDENTICAL systems look 5 points apart?
import numpy as np
r = np.random.default_rng(0); TRUE = .80
s = r.binomial(100, TRUE, 12); print("the same system, twelve tests with 100 questions each:\n ", "  ".join(f"{x}%" for x in s), f"  → from {s.min()} to {s.max()}%\n")
print("questions | 95% of all results lie between | two identical systems at least 5 points apart | cost by hand (₹25 each)")
for n in (30, 60, 100, 200, 400, 1000, 2000): x, y = r.binomial(n, TRUE, (2, 200000)) / n; lo, hi = np.quantile(x, (.025, .975)); print(f"{n:9} | {lo:15.0%} – {hi:.0%} (± {(hi - lo) / 2 * 100:.0f} points) | {np.mean(np.abs(x - y) >= .0499):46.0%} | ₹{n * 25:,}")
print("\nrule of thumb: ± 1 / √n → 100 questions ± 10, 400 ± 5, 10,000 ± 1. Half the wobble = four times the questions")
def pick(versions, n, runs=20000): x = r.binomial(n, TRUE, (runs, versions)) / n; return x.max(1).mean()
print("\nthe best of several equally good versions (all really 80%), 100 questions:"); [print(f"  best of {v:2}: looks like {pick(v, 100):.1%}") for v in (1, 2, 5, 10, 20)]
