# Purpose: comparing two versions on THE SAME questions. Only the questions where they differ say anything (McNemar's test). Shown on the shop's versions from topic 89, then in a simulation: how many questions do you need, paired and unpaired?
import numpy as np
from math import comb
from evalset import VERSIONS, run
def sign(b, c): n = b + c; return min(1., 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n) if n else 1.          # b: only A right, c: only B right. How easily would a coin do that?
def unpaired(k1, k2, n): from math import erf; p = (k1 + k2) / 2 / n; s = np.sqrt(2 * p * (1 - p) / n); z = abs(k1 - k2) / n / s if s else 0; return 1 - erf(z / np.sqrt(2))
if __name__ == "__main__":
    R = {v: np.array([x["ok"] for x in run(v)]) for v in VERSIONS}; a = R[list(VERSIONS)[1]]; print("60 questions, each version against v2\n" + f"{'':34} right | both | only v2 | only this one | neither | by chance (paired) | (as if two separate groups)")
    for v, b in R.items():
        if b is not a: x, y = int((a & ~b).sum()), int((~a & b).sum()); print(f"{v:34} {b.sum():5} | {(a & b).sum():4} | {x:7} | {y:13} | {(~a & ~b).sum():7} | {sign(x, y):18.0%} | {unpaired(a.sum(), b.sum(), 60):.0%}")
    r = np.random.default_rng(0); print("\nA is right in 80%, B in 85%. How often does the test notice it (error threshold 5%)?\nquestions | separate groups | same questions, differ in 15% of cases | … differ in 7%")
    def power(n, d, runs=3000): x = r.multinomial(n, [(d - .05) / 2, (d + .05) / 2, 1 - d], runs); return np.mean([sign(int(b), int(c)) < .05 for b, c, _ in x])
    for n in (100, 200, 400, 800, 1600): u = np.mean([unpaired(i, j, n) < .05 for i, j in zip(r.binomial(n, .8, 3000), r.binomial(n, .85, 3000))]); print(f"{n:9} | {u:15.0%} | {power(n, .15):39.0%} | {power(n, .07):.0%}")
