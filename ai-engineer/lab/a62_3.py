# Purpose: how much weight for keywords, how much for meaning? Adds the two scores (scaled to 0–1) with a weight, looks for the best one, and checks honestly on questions that weren't used for choosing.
import numpy as np
from a62_1 import BM25
from a62_2 import place, rrf
from rag import KNOWN, P, PUBLIC, TEXTS, V, embed
shop = BM25(TEXTS); hide = lambda s: np.where(PUBLIC, s, -9.); B, S, G = [], [], []
def scale(s): x = s[PUBLIC]; return np.where(PUBLIC, (s - x.min()) / (x.max() - x.min() + 1e-9), -9.)
for q, _, src, kind in KNOWN: B.append(scale(shop.scores(q))); S.append(scale(V @ embed([q], kind="query")[0])); G.append([i for i, p in enumerate(P) if p[0] in src])
mrr = lambda w, idx: np.mean([1 / place((1 - w) * B[i] + w * S[i], G[i]) for i in idx]); every = range(len(KNOWN)); grid = np.round(np.arange(0, 1.01, .1), 1)
print("weight of the vectors  ", "  ".join(f"{w:4}" for w in grid)); print("mean of 1/rank         ", "  ".join(f"{mrr(w, every):.2f}" for w in grid)); print(f"RRF, nothing to set     {np.mean([1 / place(rrf(hide(B[i]), hide(S[i])), G[i]) for i in every]):.2f}")
rng = np.random.default_rng(0); test, chosen = [], []
for _ in range(200): o = rng.permutation(len(KNOWN)); a, b = o[:25], o[25:]; w = grid[np.argmax([mrr(w, a) for w in grid])]; chosen.append(w); test.append(mrr(w, b))
print(f"\n200 times: choose the weight with 25 questions, test with the other 26: 1/rank {np.mean(test):.2f}; chosen weights from {min(chosen)} to {max(chosen)}, mostly {max(set(chosen), key=chosen.count)}")
for kind in ("plain", "code", "table"): i = [k for k, x in enumerate(KNOWN) if x[3] == kind]; print(f"  best weight for {kind:6}: {grid[np.argmax([mrr(w, i) for w in grid])]}   ({max(mrr(w, i) for w in grid):.2f})")
