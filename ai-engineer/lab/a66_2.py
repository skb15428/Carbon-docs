# Purpose: deciding when to search again (corrective RAG). First search as typed; a reranker gives marks; only if the best mark is low, reword the question and search again. On the 24 messy messages: how many are found, and for how many was the second round needed?
import numpy as np
from lab import rerank
from a62_1 import BM25
from a62_2 import place, rrf
from a64_1 import HAND, MESSY, vec
from rag import P, PUBLIC, TEXTS
bm = BM25(TEXTS); hide = lambda s: np.where(PUBLIC, s, -9.); gold = [[i for i, p in enumerate(P) if p[0] == g] for _, g in MESSY]
def marks(q, first, n=10): top = np.argsort(-first)[:n]; s = first - 1000.; s[top] = rerank(q, [TEXTS[i] for i in top]); return s
def round1(q): return marks(q, vec(q))
def round2(q): g = HAND[[m[0] for m in MESSY].index(q)]; return marks(g, rrf(vec(g), hide(bm.scores(g))), 20)                                               # reworded (here by a person, stands for a good model), keywords too, more candidates
A, B = [round1(q) for q, _ in MESSY], [round2(q) for q, _ in MESSY]; best = np.array([a.max() for a in A]); a, b = ([place(s, g) for s, g in zip(S, gold)] for S in (A, B)); show = lambda r: f"first {sum(x == 1 for x in r):2} | among 4 {sum(x <= 4 for x in r):2} | 1/rank {np.mean([1 / x for x in r]):.2f}"
print(f"{'one round':34} {show(a)} | second round for  0 of 24"); print(f"{'always two rounds':34} {show(b)} | second round for 24 of 24")
for t in (-9, -6, -3, 0): r = [y if m < t else x for x, y, m in zip(a, b, best)]; print(f"{f'second round if best mark < {t}':34} {show(r)} | second round for {int((best < t).sum()):2} of 24")
low = best < -6; print(f"\nis the mark a good adviser? right passage among the first 4: when the mark is high {np.mean([x <= 4 for x, l in zip(a, low) if not l]):.0%}, when it's low {np.mean([x <= 4 for x, l in zip(a, low) if l]):.0%}")
