# Purpose: a new passage should be findable at once. Building it into a large network takes long, and a search that has to wait for it even longer. How databases do it: into a notebook first (compared exactly), full notebooks become finished small indexes, and in the background small ones are merged. Really measured with faiss.
import time, faiss, numpy as np
from vecs import exact, hits, world
faiss.omp_set_num_threads(2)
def graph(X): i = faiss.IndexHNSWFlat(X.shape[1], 16, faiss.METRIC_INNER_PRODUCT); i.hnsw.efConstruction = 80; i.hnsw.efSearch = 48; i.add(X); return i
class Pieces:          # notebook + finished pieces
    def __init__(s, d, full=5000, most=4): s.note, s.n, s.P, s.full, s.most, s.merged = np.zeros((full, d), "float32"), 0, [], full, most, 0; s.base = 0
    def add(s, x):
        s.note[s.n] = x; s.n += 1
        if s.n == s.full: s.close()
    def close(s): s.P.append((s.base, s.note[:s.n].copy(), None)); s.base += s.n; s.n = 0
    def background(s):          # what another thread does: turn notebooks into graphs, merge the small ones
        s.P = [(b, X, g or graph(X)) for b, X, g in s.P]
        while len(s.P) > s.most:
            k = min(range(len(s.P) - 1), key=lambda j: len(s.P[j][1]) + len(s.P[j + 1][1])); (b, X, _), (_, Y, _) = s.P[k], s.P[k + 1]; Z = np.concatenate([X, Y]); s.merged += len(Z); s.P[k:k + 2] = [(b, Z, graph(Z))]
    def search(s, q, k=10):
        R = []
        for b, X, g in s.P:
            if g is None: S = X @ q; I = np.argpartition(-S, k)[:k]; R += [(float(S[i]), b + int(i)) for i in I]
            else: D, I = g.search(q[None], k); R += [(float(a), b + int(i)) for a, i in zip(D[0], I[0]) if i >= 0]
        if s.n: S = s.note[:s.n] @ q; I = np.argsort(-S)[:k]; R += [(float(S[i]), s.base + int(i)) for i in I]
        return [i for _, i in sorted(R, reverse=True)[:k]]
if __name__ == "__main__":
    X, Q, *_ = world(60_000); right = exact(X, Q); ms = lambda f: (lambda t: ([f(q) for q in Q], (time.perf_counter() - t) / len(Q) * 1000))(time.perf_counter()); t = time.perf_counter(); big = graph(X[:40_000]); t0 = time.perf_counter() - t
    T = []; [(a := time.perf_counter(), big.add(X[i:i + 1]), T.append(time.perf_counter() - a)) for i in range(40_000, 42_000)]; big.add(X[42_000:]); A, m1 = ms(lambda q: big.search(q[None], 10)[1][0]); T.sort()
    P = Pieces(64); [P.add(x) for x in X[:40_000]]; P.background(); U = []; [(a := time.perf_counter(), P.add(x), U.append(time.perf_counter() - a)) for x in X[40_000:42_000]]; U.sort(); [P.add(x) for x in X[42_000:58_000]]; B, m2 = ms(P.search); P.background(); [P.add(x) for x in X[58_000:]]; D, m3 = ms(P.search)
    print("60,000 vectors of 64 numbers\n\nway                              | one new passage: middle, slowest 1% | question | hits"); print(f"straight into one large graph    | {T[1000] * 1000:7.3f} ms, {T[-20] * 1000:10.3f} ms | {m1:5.2f} ms | {hits(A, right):.1%}"); r58 = exact(X[:58_000], Q); print(f"notebook + pieces, not merged yet| {U[1000] * 1000:7.3f} ms, {U[-20] * 1000:10.3f} ms | {m2:5.2f} ms | {hits(B, r58):.1%}"); print(f"after merging in the background  | {'the same':>22} | {m3:5.2f} ms | {hits(D, right):.1%}"); print(f"\nprice of merging: {P.merged:,} vectors built in again for 60,000 new ones = {P.merged / 60_000:.1f} times; pieces at the end: {[len(p[1]) for p in P.P]} + notebook {P.n}")
