# Purpose: step 2: a small HNSW in pure Python. Each point is linked to its near neighbours; a few are also on higher floors with long links. Searching = always walk to the neighbour that's nearer. Compared with hnswlib.
import heapq, math, random, time, numpy as np
from vecs import exact, hits, world
class HNSW:
    def __init__(s, X, M=16, ef_build=100, diverse=True, floors=True, seed=0):
        s.X, s.M, s.ef_b, s.diverse, s.floors = X, M, ef_build, diverse, floors; s.links = []; s.top = -1; s.entry = None; s.r = random.Random(seed); s.counted = 0
    def d(s, i, q): s.counted += 1; return 1 - float(s.X[i] @ q)          # distance = 1 − cosine
    def layer(s, q, start, ef, L):          # best-first walk on one floor; returns the ef nearest found, as (distance, id)
        seen = set(start); near = [(s.d(i, q), i) for i in start]; best = [(-d, i) for d, i in near]; heapq.heapify(near); heapq.heapify(best)
        while near:
            d, i = heapq.heappop(near)
            if d > -best[0][0]: break          # everything still waiting is further than the worst of the best: stop
            for j in s.links[i].get(L, ()):
                if j in seen: continue
                seen.add(j); e = s.d(j, q)
                if len(best) < ef or e < -best[0][0]: heapq.heappush(near, (e, j)); heapq.heappush(best, (-e, j)); len(best) > ef and heapq.heappop(best)
        return sorted((-d, i) for d, i in best)
    def choose(s, cand, m):          # keep a neighbour only if it's nearer to me than to the ones already kept: links in all directions
        if not s.diverse: return [i for _, i in cand[:m]]
        out = []
        for d, i in cand:
            if all(1 - float(s.X[i] @ s.X[j]) > d for j in out): out.append(i)
            if len(out) == m: break
        return out
    def add(s, i):
        q = s.X[i]; L = int(-math.log(1 - s.r.random()) / math.log(s.M)) if s.floors else 0; s.links.append({l: [] for l in range(L + 1)})
        if s.entry is None: s.entry, s.top = i, L; return
        e = [s.entry]
        for l in range(s.top, L, -1): e = [s.layer(q, e, 1, l)[0][1]]          # high floors: only the one nearest, quickly downwards
        for l in range(min(L, s.top), -1, -1):
            c = s.layer(q, e, s.ef_b, l); m = s.M * 2 if l == 0 else s.M; s.links[i][l] = s.choose(c, m); e = [j for _, j in c]
            for j in s.links[i][l]:
                n = s.links[j][l]; n.append(i)
                if len(n) > m: s.links[j][l] = s.choose(sorted((1 - float(s.X[x] @ s.X[j]), x) for x in n), m)
        if L > s.top: s.entry, s.top = i, L
    def search(s, q, k=10, ef=50):
        e = [s.entry]
        for l in range(s.top, 0, -1): e = [s.layer(q, e, 1, l)[0][1]]
        return [i for _, i in s.layer(q, e, max(ef, k), 0)[:k]]
if __name__ == "__main__":
    X, Q, _, _ = world(20_000, q=200); R = exact(X, Q); import hnswlib
    for name, kw in (("with floors, links in all directions", {}), ("only the nearest as links", dict(diverse=False)), ("one floor, no long links", dict(floors=False))):
        h = HNSW(X, **kw); t = time.perf_counter(); [h.add(i) for i in range(len(X))]; b = time.perf_counter() - t; out = []
        for ef in (10, 40, 160): h.counted = 0; t = time.perf_counter(); F = [h.search(q, ef=ef) for q in Q]; out.append(f"ef {ef:3}: hits {hits(F, R):5.1%}, {h.counted / len(Q):5.0f} distances, {(time.perf_counter() - t) / len(Q) * 1000:4.1f} ms")
        print(f"{name} (built in {b:.0f} s, top floor {h.top}):\n   " + "\n   ".join(out))
    p = hnswlib.Index("ip", 64); p.init_index(len(X), M=16, ef_construction=100, random_seed=0); t = time.perf_counter(); p.add_items(X); b = time.perf_counter() - t
    for ef in (10, 40, 160): p.set_ef(ef); t = time.perf_counter(); I, _ = p.knn_query(Q, 10); print(f"hnswlib, ef {ef:3}: hits {hits(I, R):5.1%}, {(time.perf_counter() - t) / len(Q) * 1000:.3f} ms (built in {b:.1f} s, in C++)")
