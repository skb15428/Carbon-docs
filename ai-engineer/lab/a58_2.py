# Purpose: what do deleting and changing do to an HNSW index? Deleted points stay in the network as gravestones: measures hits and time while more and more is deleted, and after rebuilding.
import time, hnswlib, numpy as np
rng = np.random.default_rng(0); N, D, K = 60_000, 96, 10; c = rng.normal(size=(600, D)); unit = lambda x: (x / np.linalg.norm(x, axis=1, keepdims=True)).astype(np.float32); X = unit(c[rng.integers(0, 600, N)] + .9 * rng.normal(size=(N, D))); Q = unit(X[rng.choice(N, 300)] + .05 * rng.normal(size=(300, D)))
def build(ids): ix = hnswlib.Index("ip", D); ix.init_index(N, ef_construction=100, M=16); ix.set_num_threads(2); t = time.perf_counter(); ix.add_items(X[ids], ids); ix.set_num_threads(1); ix.set_ef(40); return ix, time.perf_counter() - t
ix, built = build(np.arange(N)); alive = np.ones(N, bool); order = rng.permutation(N); print(f"build {N:,}: {built:.1f} s\ndeleted | recall@10 | ms per question | points in memory | needed")
def test(ix):
    ids = np.flatnonzero(alive); r = 0; t = 0
    for q in Q: s = time.perf_counter(); g = ix.knn_query(q, K)[0][0]; t += time.perf_counter() - s; r += len(set(g) & set(ids[np.argsort(-(X[ids] @ q))[:K]])) / K
    return r / len(Q), t / len(Q) * 1000
done = 0
for share in (0, .3, .6, .9, .97):
    for i in order[done:int(share * N)]: ix.mark_deleted(i)
    done = int(share * N); alive[order[:done]] = False; r, ms = test(ix); print(f"{share:6.0%}  | {r:8.1%}  | {ms:15.3f} | {N:16,} | {alive.sum():,}")
ix, built = build(np.flatnonzero(alive)); r, ms = test(ix); print(f"rebuilt | {r:8.1%}  | {ms:15.3f} | {alive.sum():16,} | {alive.sum():,}   ({built:.2f} s)")
