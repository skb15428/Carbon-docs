# Purpose: k nearest neighbours without a loop. Finding the k smallest without sorting everything, votes, blocks for the memory, and the trap: a column that shouts everyone else down.
import numpy as np, time
from b2_2 import dist2
def nearest(Q, X, k, block=1000):
    out = np.empty((len(Q), k), int)
    for i in range(0, len(Q), block):
        D = dist2(Q[i:i + block], X); top = np.argpartition(D, k - 1, 1)[:, :k]; out[i:i + block] = np.take_along_axis(top, np.take_along_axis(D, top, 1).argsort(1), 1)          # only the k smallest are put in order
    return out
def vote(y, idx, classes): V = np.zeros((len(idx), classes), int); np.add.at(V, (np.arange(len(idx))[:, None], y[idx]), 1); return V.argmax(1)          # a tie goes to the smaller number: say so!
if __name__ == "__main__":
    from sklearn.datasets import load_digits, load_wine; from sklearn.neighbors import KNeighborsClassifier
    X, y = load_digits(return_X_y=True); r = np.random.default_rng(0); p = r.permutation(len(X)); X, y = X[p], y[p]; A, B, ya, yb = X[:1200], X[1200:], y[:1200], y[1200:]
    print("handwritten digits, 1,200 known, 597 new. right with k ="); print("   " + "  ".join(f"{k}: {np.mean(vote(ya, nearest(B, A, k), 10) == yb):.1%}" for k in (1, 3, 5, 15, 50, 300))); same = np.mean(vote(ya, nearest(B, A, 5), 10) == KNeighborsClassifier(5, algorithm="brute").fit(A, ya).predict(B)); print(f"   the same answer as scikit-learn (k = 5): {same:.0%}")
    X, y = load_wine(return_X_y=True); p = r.permutation(len(X)); X, y = X[p], y[p]; f = lambda X: np.mean([np.mean(vote(np.delete(y, i), nearest(X[i:i + 1], np.delete(X, i, 0), 5), 3) == y[i]) for i in range(len(X))]); print(f"\nwines, 13 measurements, k = 5: raw {f(X):.0%}, all columns on the same scale {f((X - X.mean(0)) / X.std(0)):.0%} (one column goes up to {X.max():,.0f}, another up to {X.max(0).min():.1f})")
    D = r.normal(size=(200, 100_000)).astype(np.float32); t = time.perf_counter(); a = np.argsort(D, 1)[:, :10]; t1 = time.perf_counter() - t; t = time.perf_counter(); b = np.argpartition(D, 9, 1)[:, :10]; t2 = time.perf_counter() - t; print(f"\nthe 10 smallest of 100,000, 200 times: sort everything {t1 * 1000:.0f} ms, argpartition {t2 * 1000:.0f} ms; same ten: {all(set(x) == set(z) for x, z in zip(a, b))}")
    print("\nmany columns that mean nothing (digits + noise columns), k = 5:", "  ".join(f"+{n}: {np.mean(vote(ya, nearest(np.c_[B, r.normal(0, 6, (len(B), n))], np.c_[A, r.normal(0, 6, (len(A), n))], 5), 10) == yb):.0%}" for n in (0, 64, 256, 1024)))
