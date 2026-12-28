# Purpose: does a second, slower look bring anything? First search 20 passages, then have a cross-encoder read question and passage together, and sort anew. With places and times.
import time, numpy as np
from lab import rerank
from a62_1 import BM25
from a62_2 import place, ranks, rrf
from rag import KNOWN, P, PUBLIC, TEXTS, V, embed
bm = BM25(TEXTS); hide = lambda s: np.where(PUBLIC, s, -9.)
def second_look(q, first, n): top = np.argsort(-first)[:n]; s = first - 1000.; s[top] = rerank(q, [TEXTS[i] for i in top]); return s                    # only the first n are read again, the rest stays behind them
if __name__ == "__main__":
    gold = [[i for i, p in enumerate(P) if p[0] in x[2]] for x in KNOWN]; B = [hide(bm.scores(x[0])) for x in KNOWN]; S = [hide(V @ embed([x[0]], kind="query")[0]) for x in KNOWN]; H = [rrf(b, s) for b, s in zip(B, S)]
    show = lambda n, L: (lambda r: print(f"{n:32} first {sum(x == 1 for x in r):2} | among 4 {sum(x <= 4 for x in r):2} | 1/rank {np.mean([1 / x for x in r]):.2f}"))([place(s, g) for s, g in zip(L, gold)])
    for n, L in (("keywords", B), ("vectors", S), ("merged", H)): show(n, L); show("   + second look at 20", [second_look(x[0], s, 20) for x, s in zip(KNOWN, L)])
    print("\nmerged, second look at the first n:"); t0 = None
    for n in (5, 10, 20, 50): t = time.time(); L = [second_look(x[0], s, n) for x, s in zip(KNOWN, H)]; ms = (time.time() - t) / len(KNOWN) * 1000; r = [place(s, g) for s, g in zip(L, gold)]; print(f"  n = {n:2}: 1/rank {np.mean([1 / x for x in r]):.2f}, {ms:5.0f} ms per question")
    q = "My blender arrived broken, what now?"; i = [x[0] for x in KNOWN].index(q); L = second_look(q, H[i], 20); print(f"\n{q}\n  before:", [P[j][0] for j in np.argsort(-H[i])[:3]], "\n  after: ", [(P[j][0], round(float(L[j]), 1)) for j in np.argsort(-L)[:3]])
