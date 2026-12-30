# Purpose: “similar to this, but only from 2026 and in Tamil”. If the filter lets through half of them search first and leave out. If it lets through 0.05% compare those few exactly. The database has to guess beforehand which case it is. How well does that work, and what if it guesses wrongly?
import time, faiss, numpy as np
from vecs import exact, hits, world
faiss.omp_set_num_threads(1)
if __name__ == "__main__":
    X, Q, t, _ = world(); Q = Q[:120]; n = len(X); r = np.random.default_rng(3); year = r.choice([2023, 2024, 2025, 2026], n, p=[.2, .25, .3, .25]); lang = r.choice(["en", "hi", "ta", "bn"], n, p=[.8, .15, .04, .01]); kind = np.where(r.random(n) < .02, "contract", "other"); g = faiss.IndexHNSWFlat(64, 16, faiss.METRIC_INNER_PRODUCT); g.hnsw.efConstruction = 100; g.add(X)
    F = {"year 2026": year == 2026, "Hindi": lang == "hi", "Tamil, 2026": (lang == "ta") & (year == 2026), "Bengali contract, 2026": (lang == "bn") & (kind == "contract") & (year == 2026)}; guess = {"year 2026": .25, "Hindi": .15, "Tamil, 2026": .04 * .25, "Bengali contract, 2026": .01 * .02 * .25}
    def after(q, m): g.hnsw.efSearch = 256; I = g.search(q[None], 256)[1][0]; return [i for i in I if i >= 0 and m[i]][:10]          # search, then leave out
    def first(q, w): S = X[w] @ q; return w[np.argsort(-S)[:10]]          # only the ones that are allowed, exactly
    def inside(q, sel): p = faiss.SearchParametersHNSW(sel=sel, efSearch=256); return [i for i in g.search(q[None], 10, params=p)[1][0] if i >= 0]          # walk through the graph, only collect allowed ones
    print("200,000 vectors; in each case: hits of the ten best that are allowed, and time per question\n\nfilter                  | lets through | search, then leave out | first filter, then exact | filter in the graph")
    R = {}
    for name, m in F.items():
        w = np.flatnonzero(m); right = [set(w[np.argsort(-(X[w] @ q))[:10]]) for q in Q]; sel = faiss.IDSelectorBatch(w); T = []
        for f, a in ((after, m), (first, w), (inside, sel)): a0 = time.perf_counter(); O = [f(q, a) for q in Q]; T.append((hits(O, right), (time.perf_counter() - a0) / len(Q) * 1000))
        R[name] = T; print(f"{name:24}| {m.mean():12.3%} | " + " | ".join(f"{h:6.0%}, {x:8.2f} ms   " for h, x in T))
    plan = lambda p: 1 if p * n < 20_000 else 2; print("\nthe planner's rule: under 20,000 allowed ones exactly, otherwise in the graph"); [print(f"   {k:24} guessed {guess[k] * n:8,.0f}, really {F[k].sum():6,} → {['', 'exactly', 'in the graph'][plan(guess[k])]}: {R[k][plan(guess[k])][0]:.0%} in {R[k][plan(guess[k])][1]:.2f} ms") for k in F]
    far = np.isin(t, np.argsort(np.bincount(t))[-6:]) & (r.random(n) < .5); w = np.flatnonzero(far); sel = faiss.IDSelectorBatch(w); Z = [i for i in range(len(Q)) if not np.isin(t[exact(X, Q[i:i + 1], 1)[0].copy().pop()], np.argsort(np.bincount(t))[-6:])][:60]; right = [set(w[np.argsort(-(X[w] @ Q[i]))[:10]]) for i in Z]
    print(f"\ntrap: the filter lets through {far.mean():.0%}, but all of it's about quite different topics from the question. In the graph: {hits([inside(Q[i], sel) for i in Z], right):.0%} of the right ones; exactly: 100%. The size alone isn't enough; if the graph finds too few: change over")
