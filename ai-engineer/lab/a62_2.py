# Purpose: keywords or meaning? Three kinds of questions: 200 part numbers, the shop's questions in everyday words, and the same after merging both lists (reciprocal rank fusion).
import numpy as np
from a62_1 import BM25
from rag import KNOWN, P, PUBLIC, TEXTS, V, embed
rng = np.random.default_rng(0)
def ranks(s): r = np.empty(len(s), int); r[np.argsort(-s, kind="stable")] = np.arange(1, len(s) + 1); return r
def rrf(*lists, k=60): return sum(1 / (k + ranks(s)) for s in lists)          # only the places count, not the scores
def place(s, good): return min(ranks(s)[i] for i in good)
if __name__ == "__main__":
    kinds = ["steel bolt", "rubber seal", "copper coil", "plastic cap", "glass lid", "bearing ring", "carbon brush", "fuse holder"]; codes = rng.choice(9000, 200, replace=False) + 1000
    parts = [f"Part P-{c}: {kinds[i % 8]} for the housing, in stock, price {rng.integers(20, 900)} rupees." for i, c in enumerate(codes)]; bm, W = BM25(parts), embed(parts); Q = [f"Is P-{c} in stock?" for c in codes]; E = embed(Q, kind="query")
    print("200 part numbers, right one first:"); [print(f"  {n:20} {np.mean([place(f(i), [i]) == 1 for i in range(200)]):4.0%}") for n, f in (("keywords (BM25)", lambda i: bm.scores(Q[i])), ("vectors (bge)", lambda i: W @ E[i]), ("both merged (RRF)", lambda i: rrf(bm.scores(Q[i]), W @ E[i])))]
    i = 5; j = int(np.argmax(W @ E[i])); print("  asked for", f"P-{codes[i]}, vectors found:", parts[j][:32])
    hide = lambda s: np.where(PUBLIC, s, -9); shop = BM25(TEXTS); rows = []
    for q, _, src, kind in KNOWN: g = [i for i, p in enumerate(P) if p[0] in src]; b, v = hide(shop.scores(q)), hide(V @ embed([q], kind="query")[0]); rows.append((kind, q, place(b, g), place(v, g), place(rrf(b, v), g)))
    print("\nshop, 51 questions        BM25   vectors   merged"); sel = lambda f: [r for r in rows if f(r)]
    for name, f in (("all", lambda r: True), ("everyday words", lambda r: r[0] == "plain"), ("with a code (E2 …)", lambda r: r[0] == "code"), ("table", lambda r: r[0] == "table")): x = sel(f); print(f"  {name:20} n={len(x):2} first: " + "  ".join(f"{sum(r[c] == 1 for r in x):5}" for c in (2, 3, 4)) + "   | among 4: " + "  ".join(f"{sum(r[c] <= 4 for r in x):3}" for c in (2, 3, 4)) + "   | 1/rank " + "  ".join(f"{np.mean([1 / r[c] for r in x]):.2f}" for c in (2, 3, 4)))
    print("\nonly keywords miss it:"); [print(f"  BM25 place {r[2]:2}, vectors {r[3]}, merged {r[4]}: {r[1]}") for r in sorted(rows, key=lambda r: r[3] - r[2])[:3]]; print("only vectors miss it:"); [print(f"  BM25 place {r[2]:2}, vectors {r[3]}, merged {r[4]}: {r[1]}") for r in sorted(rows, key=lambda r: r[2] - r[3])[:3]]
