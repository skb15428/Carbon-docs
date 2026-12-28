# Purpose: an HNSW index in 40 lines. Builds the network layer by layer, walks from the motorway to the side streets, and counts how many vectors it looks at. Then turns M and ef.
import heapq, math, random, numpy as np
class HNSW:
    def __init__(s, M=8, ef_build=60, seed=0): s.M, s.efb, s.X, s.G, s.top, s.rng, s.looked = M, ef_build, [], [], None, random.Random(seed), 0
    def dist(s, q, ids): s.looked += len(ids); return 1 - s.V[ids] @ q
    def walk(s, q, start, ef, layer):                                         # always go on from the nearest point that hasn't been used yet; remember the best ef
        seen = set(start); d = s.dist(q, list(start)); todo = list(zip(d, start)); heapq.heapify(todo); best = [(-x, i) for x, i in todo]; heapq.heapify(best)
        while todo:
            d, i = heapq.heappop(todo)
            if d > -best[0][0] and len(best) >= ef: break                     # the next one is worse than everything we have: finished
            new = [j for j in s.G[layer][i] if j not in seen]
            if not new: continue
            seen.update(new)
            for dj, j in zip(s.dist(q, new), new):
                if len(best) < ef or dj < -best[0][0]: heapq.heappush(todo, (dj, j)); heapq.heappush(best, (-dj, j)); len(best) > ef and heapq.heappop(best)
        return sorted((-x, i) for x, i in best)
    def pick(s, cand, m):                                                     # not simply the m nearest: only those that lead in a new direction
        out = []
        for d, i in cand:
            if len(out) < m and all(1 - s.V[i] @ s.V[j] > d for j in out): out.append(i)
        return out
    def build(s, V):
        s.V = V
        for i in range(len(V)):
            level = int(-math.log(1 - s.rng.random()) / math.log(s.M))        # most points: ground floor only; 1 of M also on the 1st, 1 of M² on the 2nd …
            while len(s.G) <= level: s.G.append({})
            start = [s.top] if s.top is not None else []
            for l in range(len(s.G) - 1, -1, -1):
                if l > level: start = [s.walk(V[i], start, 1, l)[0][1]] if start and start[0] in s.G[l] else start; continue
                here = [p for p in start if p in s.G[l]]; found = s.walk(V[i], here, s.efb, l) if here else []; s.G[l][i] = s.pick(found, s.M); cap = 2 * s.M if l == 0 else s.M
                for j in s.G[l][i]:
                    s.G[l][j].append(i)
                    if len(s.G[l][j]) > cap: near = s.G[l][j]; s.G[l][j] = s.pick(sorted(zip(1 - V[near] @ V[j], near)), cap)
                start = [p for _, p in found] or start
            if s.top is None or level > s.tl: s.top, s.tl = i, level
    def search(s, q, k, ef):
        p = [s.top]
        for l in range(s.tl, 0, -1): p = [s.walk(q, p, 1, l)[0][1]]           # motorways: only the single best way on
        return [i for _, i in s.walk(q, p, max(ef, k), 0)[:k]]                # side streets: keep ef candidates
rng = np.random.default_rng(1); N, D = 6000, 64; c = rng.normal(size=(120, D)); V = c[rng.integers(0, 120, N)] + .9 * rng.normal(size=(N, D)); V /= np.linalg.norm(V, axis=1, keepdims=True); Q = V[rng.choice(N, 200)] + .06 * rng.normal(size=(200, D)); Q /= np.linalg.norm(Q, axis=1, keepdims=True)
true = np.argsort(-(Q @ V.T), axis=1)[:, :10]
for M in (4, 8, 16):
    h = HNSW(M); h.build(V); size = [len(g) for g in h.G]; links = sum(len(x) for g in h.G for x in g.values())
    print(f"M = {M:2}: points per level {size}, {links * 4 / 1e3:.0f} KB of links")
    for ef in (10, 40, 160): h.looked = 0; r = np.mean([len(set(h.search(q, 10, ef)) & set(t.tolist())) / 10 for q, t in zip(Q, true)]); print(f"        ef = {ef:3}: recall@10 {r:5.1%}, looked at {h.looked / len(Q):4.0f} of {N:,} vectors")
