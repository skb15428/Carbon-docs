# Purpose: step 5: recall@k on a small set, honestly. 51 questions: how sure is a difference of a few questions? Recall at 1, 3, 5, 10, the mean reciprocal rank, and a range by drawing the questions again 10,000 times.
import numpy as np
from b10_1 import Index
from b10_2 import bm25
from b10_4 import rrf
from lab import embed
from rag import KNOWN, P, TEXTS
def first(s, want): o = np.argsort(-s); return next(k + 1 for k, i in enumerate(o) if P[i][0] in want)
if __name__ == "__main__":
    ix = Index(TEXTS); V = embed(TEXTS); Q = [x[0] for x in KNOWN]; E = embed(Q, kind="query"); R = {}
    for n, f in (("BM25", lambda q, e: bm25(ix, q)), ("vectors", lambda q, e: V @ e), ("RRF", lambda q, e: rrf(bm25(ix, q), V @ e))): R[n] = np.array([first(f(q, e), x[2]) for q, e, x in zip(Q, E, KNOWN)])
    print(f"{'':10}" + "".join(f"{'@' + str(k):>7}" for k in (1, 3, 5, 10)) + f"{'MRR':>7}")
    for n, r in R.items(): print(f"{n:10}" + "".join(f"{np.mean(r <= k):7.0%}" for k in (1, 3, 5, 10)) + f"{np.mean(1 / r):7.2f}")
    g = np.random.default_rng(0); I = g.integers(0, len(Q), (10_000, len(Q)))
    for a, b in (("RRF", "vectors"), ("RRF", "BM25"), ("vectors", "BM25")):
        x, y = (R[a] <= 5), (R[b] <= 5); d = (x[I].mean(1) - y[I].mean(1)); print(f"\n{a} minus {b}, @5: {x.mean() - y.mean():+.0%}, 95% of the redrawn sets between {np.percentile(d, 2.5):+.0%} and {np.percentile(d, 97.5):+.0%}; questions only {a} finds: {int((x & ~y).sum())}, only {b}: {int((y & ~x).sum())}")
