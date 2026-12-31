# Purpose: step 4: how sure is a score from 60 cases? Two ways to get a range: drawing the cases again 10,000 times, and the Wilson formula. And how many cases you'd need for a range of ±5 points.
import math, numpy as np
from b17_1 import load
from b17_2 import V, run
from b17_3 import code
def wilson(k, n, z=1.96): p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return c - h, c + h
if __name__ == "__main__":
    rows, fp = load(); g = np.random.default_rng(0)
    for v in ("v1 first try", "v3 + 8 passages", "v7 + polite", "v8 + one sentence"):
        ok = np.array([code(r) for r in run(v, V[v], rows, fp)[0]]); b = ok[g.integers(0, len(ok), (10_000, len(ok)))].mean(1); lo, hi = wilson(ok.sum(), len(ok)); print(f"{v:22} {ok.mean():4.0%}   drawn again: {np.percentile(b, 2.5):4.0%} to {np.percentile(b, 97.5):4.0%}   Wilson: {lo:4.0%} to {hi:4.0%}")
    p = .75; print("\ncases needed for ±5 points at 75%: about", math.ceil(1.96 ** 2 * p * (1 - p) / .05 ** 2), "| for ±2 points:", math.ceil(1.96 ** 2 * p * (1 - p) / .02 ** 2))
