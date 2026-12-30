# Purpose: step 1: IVF. Sort the vectors into drawers with k-means, then only open the few drawers nearest to the question. How many drawers to open decides between speed and hits.
import time, numpy as np
from b2_2 import dist2, plusplus
from vecs import exact, hits, world
def train(X, n, r, rounds=20):          # k-means on a sample: the middles of the drawers
    C = plusplus(X, n, r)
    for _ in range(rounds): g = dist2(X, C).argmin(1); C = np.array([X[g == j].mean(0) if (g == j).any() else C[j] for j in range(n)]); C /= np.linalg.norm(C, axis=1, keepdims=True)
    return C.astype(np.float32)
class IVF:
    def __init__(s, X, C): s.X, s.C = X, C; g = (X @ C.T).argmax(1); s.lists = [np.flatnonzero(g == j) for j in range(len(C))]
    def search(s, q, k=10, probe=8):
        d = np.argpartition(-(s.C @ q), probe)[:probe]; ids = np.concatenate([s.lists[j] for j in d]); sc = s.X[ids] @ q; s.looked = len(ids); return ids[np.argpartition(-sc, k)[:k]] if len(ids) > k else ids
if __name__ == "__main__":
    X, Q, t, _ = world(); R = exact(X, Q); r = np.random.default_rng(0); print(f"{len(X):,} vectors of {X.shape[1]} numbers, {len(Q)} questions")
    s = time.perf_counter(); C = train(X[r.choice(len(X), 20_000, replace=False)], 400, r); print(f"k-means on 20,000 of them, 400 drawers: {time.perf_counter() - s:.0f} s"); ix = IVF(X, C); n = np.array([len(l) for l in ix.lists]); print(f"drawer sizes: smallest {n.min()}, middle {int(np.median(n))}, largest {n.max()}")
    t0 = time.perf_counter(); [np.argpartition(-(X @ q), 10)[:10] for q in Q]; full = (time.perf_counter() - t0) / len(Q); print(f"\ncomparing with all: {full * 1000:.2f} ms per question, hits 100%")
    for p in (1, 2, 4, 8, 16, 32, 64):
        t0 = time.perf_counter(); F = []; L = 0
        for q in Q: F.append(ix.search(q, probe=p)); L += ix.looked
        print(f"open {p:2} drawers: {L / len(Q) / len(X):5.1%} of the vectors looked at, {(time.perf_counter() - t0) / len(Q) * 1000:5.2f} ms, hits {hits(F, R):5.1%}")
    import faiss; f = faiss.IndexIVFFlat(faiss.IndexFlatIP(64), 64, 400, faiss.METRIC_INNER_PRODUCT); f.train(X[:20_000]); f.add(X); f.nprobe = 8; _, I = f.search(Q, 10); print(f"\nfaiss with the same 400 drawers, 8 opened: hits {hits(I, R):.1%}")
