# Purpose: six indexes from the library faiss on the same 200,000 vectors: building time, memory per vector, hit rate and time per question. Every index is turned up until it finds 95%, so that the comparison is fair.
import time, faiss, numpy as np
rng = np.random.default_rng(0); N, D = 200_000, 128; c = rng.normal(size=(2000, D)); X = c[rng.integers(0, 2000, N)] + .9 * rng.normal(size=(N, D)); X = (X / np.linalg.norm(X, axis=1, keepdims=True)).astype(np.float32)
Q = X[rng.choice(N, 500)] + .05 * rng.normal(size=(500, D)).astype(np.float32); Q /= np.linalg.norm(Q, axis=1, keepdims=True); IP = faiss.METRIC_INNER_PRODUCT; faiss.omp_set_num_threads(2)
flat = faiss.IndexFlatIP(D); flat.add(X); true = flat.search(Q, 10)[1]; rec = lambda g: np.mean([len(set(a) & set(b)) / 10 for a, b in zip(g, true)])
def run(name, make, knob, values, fetch=10):                                  # fetch > 10: fetch more with the short codes, then compare exactly
    t = time.perf_counter(); ix = make(); (not ix.is_trained) and ix.train(X[:60000]); ix.add(X); build = time.perf_counter() - t; size = len(faiss.serialize_index(ix)) / N; faiss.omp_set_num_threads(1)
    for v in values:
        if knob: faiss.ParameterSpace().set_index_parameter(ix, knob, v)
        t = time.perf_counter(); got = []
        for q in Q: i = ix.search(q[None], fetch)[1][0]; i = i[i >= 0]; got.append(i[np.argsort(-(X[i] @ q))[:10]] if fetch > 10 else i)
        ms = (time.perf_counter() - t) / len(Q) * 1000; r = rec(got)
        if r >= .95: break
    faiss.omp_set_num_threads(2); print(f"{name:26}{build:6.1f} s {size:7.0f} B  {str(v if knob else '–'):>6} {r:9.1%} {ms:8.2f} ms")
print("index                        build  per vector   knob  recall@10  per question"); probes = (1, 2, 4, 8, 16, 32, 64, 128, 256)
run("exact, float32", lambda: faiss.IndexFlatIP(D), None, (0,))
run("exact, 1 byte per number", lambda: faiss.IndexScalarQuantizer(D, faiss.ScalarQuantizer.QT_8bit, IP), None, (0,))
def hnsw(): h = faiss.IndexHNSWFlat(D, 16, IP); h.hnsw.efConstruction = 100; return h
run("HNSW, M = 16", hnsw, "efSearch", (16, 32, 64, 128, 256))
run("IVF, 512 rooms", lambda: faiss.index_factory(D, "IVF512,Flat", IP), "nprobe", probes)
run("IVF + PQ 32 bytes, top 100", lambda: faiss.index_factory(D, "IVF512,PQ32", IP), "nprobe", probes, 100)
run("1 bit per number, top 400", lambda: faiss.index_factory(D, "IVF512,RaBitQ", IP), "nprobe", probes, 400)
