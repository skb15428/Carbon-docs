# Purpose: "only from customer X, only from 2026": filter after, before or during the search? Measures for four filters how many of the wanted 10 hits come back, how many are right, and how long it takes.
import time, hnswlib, numpy as np
rng = np.random.default_rng(0); N, D, K = 100_000, 96, 10; c = rng.normal(size=(1000, D)); X = c[rng.integers(0, 1000, N)] + .9 * rng.normal(size=(N, D)); X = (X / np.linalg.norm(X, axis=1, keepdims=True)).astype(np.float32); Q = X[rng.choice(N, 100)] + .05 * rng.normal(size=(100, D)).astype(np.float32); tag = rng.random(N)
ix = hnswlib.Index("ip", D); ix.init_index(N, ef_construction=100, M=16); ix.set_num_threads(2); ix.add_items(X); ix.set_num_threads(1)
print("filter lets through |  after: hits, right, ms   |  before: hits, right, ms  |  during: hits, right, ms")
for share in (.5, .1, .01, .001):
    ok = tag < share; ids = np.flatnonzero(ok); true = [ids[np.argsort(-(X[ids] @ q))[:K]] for q in Q]; line = f"{share:13.1%}       |"
    def after(q): ix.set_ef(100); g = ix.knn_query(q, 100)[0][0]; return g[ok[g]][:K]                                                                     # fetch 100, throw away what doesn't fit
    def before(q): return ids[np.argsort(-(X[ids] @ q))[:K]]                                                                                            # only the permitted ones, exactly
    def during(q): ix.set_ef(100); return ix.knn_query(q, K, filter=lambda i: ok[i])[0][0]                                                              # walk through the network, but only collect permitted ones
    for f in (after, before, during):
        t = time.perf_counter(); got = []
        for q in Q:
            try: got.append(f(q))
            except RuntimeError: got.append([])                                # the network finds fewer than K
        ms = (time.perf_counter() - t) / len(Q) * 1000; line += f" {np.mean([len(g) for g in got]):5.1f}  {np.mean([len(set(g) & set(t)) / K for g, t in zip(got, true)]):6.1%}  {ms:6.2f}  |"
    print(line)
