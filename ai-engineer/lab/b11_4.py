# Purpose: step 4: adding and deleting. New vectors of a kind the drawers never saw; deleting in HNSW by marking, and what happens if half the points are marked; really removing points without repairing the links.
import time, numpy as np, hnswlib
from b11_1 import IVF, train
from b11_2 import HNSW
from vecs import exact, hits, world
if __name__ == "__main__":
    X, Q, t, _ = world(); r = np.random.default_rng(0); old = t < 300; C = train(X[old][:20_000], 400, r); A = IVF(X[old], C); n = [len(l) for l in A.lists]; B = IVF(X, C); m = np.array([len(l) for l in B.lists])
    print(f"drawers learned from topics 1–300, then the rest added: largest drawer {max(n):,} → {m.max():,}; the 5 largest now hold {np.sort(m)[-5:].sum() / len(X):.0%} of everything")
    new = X[~old][:300] + .1 * r.normal(size=(300, 64)).astype(np.float32); new /= np.linalg.norm(new, axis=1, keepdims=True); R = exact(X, new); F = []; L = 0
    for q in new: F.append(B.search(q, probe=8)); L += B.looked
    C2 = train(X[r.choice(len(X), 20_000, replace=False)], 400, r); D = IVF(X, C2); G = []; L2 = 0
    for q in new: G.append(D.search(q, probe=8)); L2 += D.looked
    print(f"questions about the new topics, 8 drawers: old drawers {hits(F, R):.0%} hits, {L / 300 / len(X):.1%} looked at; drawers learned again {hits(G, R):.0%}, {L2 / 300 / len(X):.1%}")
    Xs, Qs = X[:50_000], Q; Rs = exact(Xs, Qs); h = hnswlib.Index("ip", 64); h.init_index(len(Xs), M=16, ef_construction=100, random_seed=0, allow_replace_deleted=True); h.add_items(Xs); h.set_ef(40)
    for share in (0, .1, .5, .9):
        gone = r.choice(len(Xs), int(share * len(Xs)), replace=False); h2 = hnswlib.Index("ip", 64); h2.init_index(len(Xs), M=16, ef_construction=100, random_seed=0); h2.add_items(Xs); [h2.mark_deleted(int(i)) for i in gone]; h2.set_ef(40); keep = np.ones(len(Xs), bool); keep[gone] = False; Rk = exact(Xs, Qs, mask=keep)
        t0 = time.perf_counter(); I, _ = h2.knn_query(Qs, 10); print(f"{share:4.0%} marked as deleted, ef 40: hits {hits(I, Rk):5.1%}, {(time.perf_counter() - t0) / len(Qs) * 1000:.2f} ms")
    s = HNSW(X[:20_000]); [s.add(i) for i in range(20_000)]; Q2 = Q[:200]; before = hits([s.search(q, ef=40) for q in Q2], exact(X[:20_000], Q2)); gone = set(r.choice(20_000, 6000, replace=False).tolist())
    for i in range(20_000): s.links[i] = {l: [j for j in v if j not in gone] for l, v in s.links[i].items()} if i not in gone else {l: [] for l in s.links[i]}
    if s.entry in gone: s.entry = next(i for i in range(20_000) if i not in gone)
    seen, todo = {s.entry}, [s.entry]
    while todo: i = todo.pop(); [seen.add(j) or todo.append(j) for j in s.links[i].get(0, []) if j not in seen]
    keep = np.array([i not in gone for i in range(20_000)]); after = hits([s.search(q, ef=40) for q in Q2], exact(X[:20_000], Q2, mask=keep)); print(f"\nour HNSW, 30% really removed and their links cut without repairing: {1 - len(seen) / 14_000:.1%} of the remaining points can no longer be reached at all; hits at ef 40: {before:.1%} before, {after:.1%} after")
