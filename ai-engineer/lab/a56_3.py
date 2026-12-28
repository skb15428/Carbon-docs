# Purpose: exact or approximate? Builds an HNSW index over 200,000 vectors and shows the exchange: the more it looks at, the more of the true 10 nearest it finds, and the longer it takes. Then chooses the smallest setting that reaches your goal.
import time, hnswlib, numpy as np
rng = np.random.default_rng(0); N, D, K = 200_000, 128, 10
centres = rng.normal(size=(2000, D)); X = centres[rng.integers(0, 2000, N)] + .9 * rng.normal(size=(N, D)); X = (X / np.linalg.norm(X, axis=1, keepdims=True)).astype(np.float32)                    # texts come in topics, not evenly spread
Q = X[rng.choice(N, 500, replace=False)] + .05 * rng.normal(size=(500, D)).astype(np.float32); Q /= np.linalg.norm(Q, axis=1, keepdims=True)
t = time.perf_counter(); true = np.stack([np.argpartition(-(X @ q), K)[:K] for q in Q]); exact = (time.perf_counter() - t) / len(Q) * 1000
t = time.perf_counter(); ix = hnswlib.Index("ip", D); ix.init_index(N, ef_construction=100, M=16); ix.set_num_threads(2); ix.add_items(X); build = time.perf_counter() - t; ix.set_num_threads(1)
print(f"exact: {exact:.1f} ms per question, looks at {N:,} vectors\nindex built in {build:.0f} s\n  ef | recall@10 | ms per question | times as fast"); rows = []
for ef in (10, 20, 40, 80, 160, 320, 640):
    ix.set_ef(ef); t = time.perf_counter(); got = np.concatenate([ix.knn_query(q, K)[0] for q in Q]); ms = (time.perf_counter() - t) / len(Q) * 1000; rec = np.mean([len(set(a) & set(b)) / K for a, b in zip(got, true)]); rows.append((ef, rec, ms)); print(f"{ef:4} | {rec:9.1%} | {ms:15.2f} | {exact / ms:5.0f}")
goal = .95; ok = [r for r in rows if r[1] >= goal]; print(f"for {goal:.0%}: ef = {ok[0][0]}, {ok[0][2]:.2f} ms" if ok else "goal not reached: larger ef or a better index")
