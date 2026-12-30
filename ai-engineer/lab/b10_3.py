# Purpose: step 3: search by meaning, with NumPy only. Vectors of length 1, one matrix product, the k best without sorting everything. And two traps: the short instruction in front of the question, and a million texts in memory.
import time, numpy as np
from lab import embed
from rag import KNOWN, P, TEXTS
def top(V, q, k): s = V @ q; i = np.argpartition(-s, k)[:k]; return i[np.argsort(-s[i])]
def recall(V, Q, k=5): return np.mean([any(P[i][0] in want for i in top(V, q, k)) for q, (_, _, want, _) in zip(Q, KNOWN)])
if __name__ == "__main__":
    V = embed(TEXTS); Qq = embed([x[0] for x in KNOWN], kind="query"); Qp = embed([x[0] for x in KNOWN], kind="passage"); print(f"{len(TEXTS)} texts of the shop handbook, {len(KNOWN)} questions, vectors of {V.shape[1]} numbers, length {np.linalg.norm(V, axis=1).mean():.3f}")
    print(f"right text among the first 5: with the instruction for questions {recall(V, Qq):.0%}, without it {recall(V, Qp):.0%}"); W = V * np.random.default_rng(0).uniform(.5, 2, (len(V), 1)); print(f"if the vectors weren't of length 1 (some 2 × longer): {recall(W, Qq):.0%}")
    r = np.random.default_rng(0); X = r.normal(size=(1_000_000, 384)).astype(np.float32); X /= np.linalg.norm(X, axis=1, keepdims=True); q = X[123] + .1 * r.normal(size=384).astype(np.float32)
    for name, A in (("32 bits", X), ("16 bits", X.astype(np.float16))): t = time.perf_counter(); i = top(A, q.astype(A.dtype), 10); t = time.perf_counter() - t; print(f"1 million × 384, {name}: {A.nbytes / 1e9:.2f} GB, {t * 1000:.0f} ms per question, found itself first: {i[0] == 123}")
    t = time.perf_counter(); Q = X[:64] + .1; S = Q @ X.T; t = time.perf_counter() - t; print(f"64 questions at once: {t * 1000:.0f} ms, {t / 64 * 1000:.0f} ms each")
