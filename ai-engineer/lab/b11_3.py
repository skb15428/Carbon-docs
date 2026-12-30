# Purpose: step 3: the chart everyone asks for: hits against time per question, for comparing with all, IVF and HNSW, on 200,000 vectors. And what each one costs in memory and building time.
import time, numpy as np, faiss, hnswlib
from vecs import exact, hits, world
if __name__ == "__main__":
    X, Q, _, _ = world(); R = exact(X, Q); n = len(Q); rows = []
    t = time.perf_counter(); [np.argpartition(-(X @ q), 10)[:10] for q in Q]; rows.append(("compare with all", 1.0, (time.perf_counter() - t) / n, 0, X.nbytes))
    f = faiss.IndexIVFFlat(faiss.IndexFlatIP(64), 64, 400, faiss.METRIC_INNER_PRODUCT); t = time.perf_counter(); f.train(X[:20_000]); f.add(X); b = time.perf_counter() - t; faiss.omp_set_num_threads(1)
    for p in (1, 4, 16, 64): f.nprobe = p; t = time.perf_counter(); I = [f.search(q[None], 10)[1][0] for q in Q]; rows.append((f"IVF, {p} drawers", hits(I, R), (time.perf_counter() - t) / n, b, X.nbytes + 400 * 256))
    h = hnswlib.Index("ip", 64); h.init_index(len(X), M=16, ef_construction=100, random_seed=0); h.set_num_threads(2); t = time.perf_counter(); h.add_items(X); b = time.perf_counter() - t; h.set_num_threads(1)
    for ef in (10, 40, 160): h.set_ef(ef); t = time.perf_counter(); I = [h.knn_query(q[None], 10)[0][0] for q in Q]; rows.append((f"HNSW, ef {ef}", hits(I, R), (time.perf_counter() - t) / n, b, X.nbytes + len(X) * 16 * 2 * 4 * 1.1))
    print(f"{'':20}{'hits':>7}{'per question':>14}{'building':>10}{'memory':>9}")
    for name, a, t, b, m in rows: print(f"{name:20}{a:7.1%}{t * 1000:11.3f} ms{b:8.1f} s{m / 1e6:6.0f} MB")
