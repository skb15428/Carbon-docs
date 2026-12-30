# Purpose: does the shop search by letters or by meaning? Four hundred searches as people type them, in five styles, over 2,600 sloppily written products. Keywords (BM25), vectors (a real multilingual model), and both.
import numpy as np, sys
from lab import embed
from bazaar import Shop, BM25, ndcg, fuse
if __name__ == "__main__":
    S = Shop(); T = [p["text"] for p in S.P]; B = BM25(T); V = {m: embed(T, m) for m in ("bge", "e5")}; print("what sellers write:", *(repr(p["title"]) for p in S.P[:3]), "\n\nhow good are the first ten? (nDCG, 1 = perfect) | " + " | ".join(("exact words", "wish", "Hinglish", "typos", "part number"))); W = {n: [] for n in ("keywords", "vectors, English model", "vectors, multilingual model", "keywords + multilingual")}; zero = []; miss = {n: [] for n in W}
    for st in ("plain", "wish", "hinglish", "typo", "code"):
        Q = S.queries(80, st); E = {m: embed([q for q, *_ in Q], m, "query") for m in V}; X = {n: [] for n in W}
        for j, (q, I, _) in enumerate(Q):
            f = S.fits(I); b = B(q); s = {"keywords": b, "vectors, English model": V["bge"] @ E["bge"][j], "vectors, multilingual model": V["e5"] @ E["e5"][j]}; s["keywords + multilingual"] = fuse(b, s["vectors, multilingual model"]) if b.any() else s["vectors, multilingual model"]
            for n in W: o = np.argsort(-s[n], kind="stable"); X[n].append(ndcg(o, f)); miss[n].append((f[o[:100]] == 3).sum() / min(100, (f == 3).sum()))
            zero.append((st, not b.any()))
        for n in W: W[n].append(np.mean(X[n]))
    for n in W: print(f"{n:48}| " + " | ".join(f"{x:.2f}" for x in W[n]) + f" | all {np.mean(W[n]):.2f}, of the fitting ones among 100 found: {np.mean(miss[n]):.0%}")
    print("\nkeywords find nothing at all:", " | ".join(f"{s} {np.mean([z for t, z in zero if t == s]):.0%}" for s in ("plain", "wish", "hinglish", "typo", "code")))
    for q in ("lal kurta ladies ke liye", "my phone dies on the train"): e = embed([q], "e5", "query")[0]; print(f"\n“{q}”\n   keywords: {[S.P[i]['title'] for i in np.argsort(-B(q))[:3]]}\n   vectors:  {[S.P[i]['title'] for i in np.argsort(-(V['e5'] @ e))[:3]]}")
