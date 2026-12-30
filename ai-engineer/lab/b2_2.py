# Purpose: k-means in 12 lines. Why the beginning decides, what happens to an empty group, and how to calculate all distances without a loop and without filling the memory.
import numpy as np, time
def dist2(A, B): return np.maximum((A * A).sum(1)[:, None] - 2 * A @ B.T + (B * B).sum(1), 0)          # |a − b|² = |a|² − 2ab + |b|²: a table of n × k and nothing larger
def plusplus(X, k, r):          # k-means++: the further away from the middles so far, the more likely
    C = [X[r.integers(len(X))]]
    for _ in range(k - 1): d = dist2(X, np.array(C)).min(1); C.append(X[r.choice(len(X), p=d / d.sum())])
    return np.array(C)
def kmeans(X, k, r, start="++", steps=100):
    C = plusplus(X, k, r) if start == "++" else X[r.choice(len(X), k, replace=False)].copy()
    for t in range(steps):
        D = dist2(X, C); g = D.argmin(1); new = C.copy()
        for j in range(k): new[j] = X[g == j].mean(0) if (g == j).any() else X[D.min(1).argmax()]          # empty group: gets the point that's worst off
        if np.allclose(new, C): break
        C = new
    return C, g, D.min(1).sum(), t + 1
if __name__ == "__main__":
    from sklearn.cluster import KMeans
    r = np.random.default_rng(0); M = np.array([(x, y) for x in range(5) for y in range(5)]) * 6.; X = np.concatenate([m + r.normal(0, 1, (80, 2)) for m in M]); best = min(KMeans(25, n_init=20, random_state=0).fit(X).inertia_, 1e18); print(f"2,000 points in 25 heaps; best sum of squares {best:,.0f} (scikit-learn, 20 tries)\n")
    for s in ("random", "++"): q = np.array([kmeans(X, 25, np.random.default_rng(i), s)[2:] for i in range(50)]); print(f"start {s:7}: within 1% of the best {np.mean(q[:, 0] < best * 1.01):4.0%} of 50 tries, on average {q[:, 0].mean() / best:.2f} × the best, {q[:, 1].mean():.0f} rounds; best of 10 tries {np.mean([q[i:i + 10, 0].min() for i in range(0, 50, 10)]) / best:.2f} ×")
    A = r.normal(size=(20_000, 64)); B = r.normal(size=(100, 64)); t = time.perf_counter(); d1 = dist2(A, B); t1 = time.perf_counter() - t; t = time.perf_counter(); d2 = ((A[:, None] - B[None]) ** 2).sum(-1); t2 = time.perf_counter() - t; print(f"\nall distances, 20,000 × 100: through the product {t1 * 1000:.0f} ms and {d1.nbytes / 1e6:.0f} MB, simply subtracted {t2 * 1000:.0f} ms and {20_000 * 100 * 64 * 8 / 1e6:,.0f} MB; same result: {np.allclose(d1, d2)}")
    print("\nhow many groups? sum of squares for k = 5, 10, 20, 25, 30, 40:", " ".join(f"{min(kmeans(X, k, np.random.default_rng(i))[2] for i in range(5)):,.0f}" for k in (5, 10, 20, 25, 30, 40)))
