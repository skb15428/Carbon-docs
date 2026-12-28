# Purpose: the exercise: compare(A, B) reads two lists right/wrong for the same questions and says honestly what's known: rates with interval, difference with interval, the parts with a strict limit, and one of four verdicts.
import numpy as np
from math import comb, sqrt
def wilson(k, n, z=1.96): p = k / n; m = (p + z * z / (2 * n)) / (1 + z * z / n); d = z / (1 + z * z / n) * sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return m - d, m + d
def sign(b, c): n = b + c; return min(1., 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n) if n else 1.
def compare(A, B, part=None, useful=.02, harm=.02, rng=np.random.default_rng(0)):
    A, B = np.asarray(A, float), np.asarray(B, float); n = len(A); assert n == len(B), "the same questions, please"
    if A.ndim == 1: A, B = A[:, None], B[:, None]                              # one row per question, one column per run
    a, b = A.mean(1), B.mean(1); i = rng.integers(0, n, (4000, n)); D = (b - a)[i].mean(1); lo, hi = np.quantile(D, (.025, .975)); d = (b - a).mean(); f = lambda x: "{:.0%} ({:.0%} – {:.0%})".format(x.mean(), *wilson(x.sum(), n))
    v = "take B" if lo > 0 and d >= useful else "keep A" if hi < 0 else "B is at most 2 points worse: other reasons decide" if lo > -harm else f"don't know: about {int(np.ceil(n * ((hi - lo) / 2 / max(useful, abs(d))) ** 2 / 100) * 100)} questions needed"
    print(f"A {f(a)}, B {f(b)}, difference {d * 100:+.1f} points ({lo * 100:+.1f} to {hi * 100:+.1f}) → {v}")
    if part is not None:
        P = sorted((sign(int((a[m] > b[m]).sum()), int((b[m] > a[m]).sum())), p, (b[m] - a[m]).mean(), int(m.sum())) for p in dict.fromkeys(part) for m in [np.array([x == p for x in part])])
        for k, (pv, p, dd, m) in enumerate(P):
            if dd < 0 and pv < .05 / (len(P) - k): print(f"  careful: in “{p}” B is worse by {-dd * 100:.0f} points ({m} questions)")
    return v
if __name__ == "__main__":
    r = np.random.default_rng(4); part = r.choice(["returns", "warranty", "payment", "devices"], 800, p=[.4, .3, .2, .1]); easy = r.random(800)
    A = easy < .80; B = np.where(part == "devices", easy < .55, easy < .88); flip = r.random(800) < .04; B = B ^ flip
    print("800 questions"); assert compare(A, B, part) == "take B"; print("\nthe first 60 of them"); assert compare(A[:60], B[:60], part[:60]).startswith("don't know")
    print("\nthe same twice"); assert compare(A, A.copy()).startswith("B is at most"); print("\nworse"); assert compare(A, easy < .72) == "keep A"
