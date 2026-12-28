# Purpose: IVF (rooms) and product quantization (short codes) from scratch. How many rooms do you have to search, and what remains of the hit rate if 256 bytes become 16?
import numpy as np
rng = np.random.default_rng(0); N, D = 60_000, 64; c = rng.normal(size=(800, D)); X = c[rng.integers(0, 800, N)] + .9 * rng.normal(size=(N, D)); X = (X / np.linalg.norm(X, axis=1, keepdims=True)).astype(np.float32); Q = X[rng.choice(N, 300)] + .06 * rng.normal(size=(300, D)).astype(np.float32)
def kmeans(X, k, rounds=8):
    C = X[rng.choice(len(X), k, replace=False)].copy()
    for _ in range(rounds):
        a = np.argmin((C ** 2).sum(1) - 2 * X @ C.T, axis=1); n = np.bincount(a, minlength=k)[:, None]
        S = np.stack([np.bincount(a, weights=X[:, j], minlength=k) for j in range(X.shape[1])], 1); C = np.where(n > 0, S / np.maximum(n, 1), C).astype(np.float32)
    return C, np.argmin((C ** 2).sum(1) - 2 * X @ C.T, axis=1)
true = np.argsort(-(Q @ X.T), axis=1)[:, :10]; rec = lambda got: np.mean([len(set(a) & set(b)) / 10 for a, b in zip(got, true)])
K = 256; C, room = kmeans(X, K); rooms = [np.flatnonzero(room == i) for i in range(K)]; print(f"{N:,} vectors in {K} rooms, {min(map(len, rooms))} to {max(map(len, rooms))} in each\nnprobe | recall@10 | looked at")
for p in (1, 4, 16, 64):
    got, n = [], 0
    for q in Q: ids = np.concatenate([rooms[r] for r in np.argsort(-(C @ q))[:p]]); n += len(ids) + K; got.append(ids[np.argsort(-(X[ids] @ q))[:10]])
    print(f"{p:6} | {rec(got):8.1%}  | {n / len(Q) / N:.1%}")
print("\nproduct quantization: cut each vector into m pieces, replace every piece by the number of its nearest of 256 samples\n bytes per vector | recall@10 | first 100 rescored exactly")
for m in (8, 16, 32):
    w = D // m; books = [kmeans(X[:20000, i * w:(i + 1) * w], 256) [0] for i in range(m)]; code = np.stack([np.argmin((b ** 2).sum(1) - 2 * X[:, i * w:(i + 1) * w] @ b.T, axis=1) for i, b in enumerate(books)], 1).astype(np.uint8)
    top = []
    for q in Q: table = np.stack([b @ q[i * w:(i + 1) * w] for i, b in enumerate(books)]); s = table[np.arange(m), code].sum(1); top.append(np.argsort(-s)[:100])     # only look up and add: no multiplying any more
    print(f"  {D * 4} → {m:2}        | {rec([t[:10] for t in top]):8.1%}  | {rec([t[np.argsort(-(X[t] @ q))[:10]] for t, q in zip(top, Q)]):.1%}")
