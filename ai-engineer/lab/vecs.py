# vecs.py: 200,000 invented vectors with structure (topics of different sizes, as with real texts), questions near them, and the right answers worked out exactly. Used by page A25.
import numpy as np
def world(n=200_000, d=64, topics=400, q=300, seed=0):
    r = np.random.default_rng(seed); C = r.normal(size=(topics, d)); w = r.pareto(1.2, topics) + .2; w /= w.sum(); t = r.choice(topics, n, p=w); X = C[t] + .75 * r.normal(size=(n, d)); i = r.choice(n, q); Q = X[i] + .45 * r.normal(size=(q, d)); f = lambda a: (a / np.linalg.norm(a, axis=1, keepdims=True)).astype("float32"); return f(X), f(Q), t, i
def exact(X, Q, k=10, mask=None):          # the right ones, by comparing with all of them
    S = Q @ X.T
    if mask is not None: S[:, ~mask] = -9
    I = np.argpartition(-S, k, axis=1)[:, :k]; return [set(row) for row in I]
def hits(found, right): return sum(len(set(map(int, f)) & r) for f, r in zip(found, right)) / sum(len(r) for r in right)
