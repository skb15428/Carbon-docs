# Purpose: step 5: comparing two versions on the same cases. Not two separate ranges, but the difference case by case: how many only A gets right, how many only B. Drawn again 10,000 times, and an exact test (McNemar).
import math, numpy as np
from b17_1 import load
from b17_2 import V, run
from b17_3 import code
def compare(a, b, rows, fp, g=np.random.default_rng(0)):
    A = np.array([code(r) for r in run(a, V[a], rows, fp)[0]]); B = np.array([code(r) for r in run(b, V[b], rows, fp)[0]]); I = g.integers(0, len(A), (10_000, len(A))); d = B[I].mean(1) - A[I].mean(1)
    win, loss = int((B & ~A).sum()), int((A & ~B).sum()); n = win + loss; p = min(1, 2 * sum(math.comb(n, k) for k in range(min(win, loss) + 1)) / 2 ** n) if n else 1.          # exact McNemar: only the cases that differ count
    return B.mean() - A.mean(), np.percentile(d, 2.5), np.percentile(d, 97.5), win, loss, p
if __name__ == "__main__":
    rows, fp = load(); print(f"{'':42}{'difference':>11}{'range (95%)':>16}{'better':>8}{'worse':>7}{'p':>7}")
    for a, b in (("v1 first try", "v3 + 8 passages"), ("v3 + 8 passages", "v7 + polite"), ("v3 + 8 passages", "v8 + one sentence"), ("v2 + “only from the sources”", "v6 + refuses when nothing fits")):
        d, lo, hi, w, l, p = compare(a, b, rows, fp); print(f"{a[:18] + ' → ' + b[:20]:42}{d:+11.0%}{lo:+8.0%} to {hi:+4.0%}{w:8}{l:7}{p:7.2f}")
