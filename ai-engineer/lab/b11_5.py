# Purpose: solution to the exercise: search only among one customer's vectors. Filter afterwards, filter during the walk, or compare with all of his: which one when? Measured for customers with 50%, 5% and 0.5% of the vectors.
import time, numpy as np, hnswlib
from vecs import exact, hits, world
def search(h, X, q, ok, k=10, ef=40):
    share = ok.mean()
    if ok.sum() < 10_000: ids = np.flatnonzero(ok); return ids[np.argsort(-(X[ids] @ q))[:k]], "his only"          # few: simply compare with all of his (10,000 × 64 is a fraction of a millisecond)
    h.set_ef(max(ef, int(k / share * 2))); return h.knn_query(q[None], k, filter=lambda i: ok[i])[0][0], "filter in the walk"
if __name__ == "__main__":
    X, Q, _, _ = world(100_000); h = hnswlib.Index("ip", 64); h.init_index(len(X), M=16, ef_construction=100, random_seed=0); h.add_items(X); r = np.random.default_rng(0)
    for share in (.5, .2, .05, .005):
        ok = r.random(len(X)) < share; R = exact(X, Q, mask=ok); h.set_ef(40); I, _ = h.knn_query(Q, 10); after = [[i for i in row if ok[i]] for row in I]; t = time.perf_counter(); F = [search(h, X, q, ok) for q in Q]; t = (time.perf_counter() - t) / len(Q)
        print(f"customer with {share:5.1%}: filter afterwards {hits(after, R):5.1%} ({np.mean([len(a) for a in after]):.1f} of 10 results) | ours ({F[0][1]}) {hits([f for f, _ in F], R):5.1%}, {t * 1000:.2f} ms")
    assert hits([f for f, _ in F], R) > .95; print("everything right")
