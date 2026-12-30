# Purpose: before and after, for real: the search model, the reranker behind it, and both together, on three exams. The reranker gets 40 steps as well: for each question the right passage against three wrong ones.
import numpy as np, torch, torch.nn.functional as F
from finder import ASK, IDS, NORMAL, TEXT, Enc, desk, keep
from a133_2 import usable, written
from a133_3 import careful, mine
at = {p: i for i, p in enumerate(IDS)}
def train_rank(m, D, H, steps=60, lr=3e-5, B=8, seed=0):
    o = torch.optim.AdamW(m.parameters(), lr); r = np.random.default_rng(seed)
    for s in range(steps):
        P = []
        for j in r.integers(0, len(D), B): q, p = D[j]; neg = (H[q] + [IDS[i] for i in r.integers(0, len(IDS), 3)])[:3]; P += [(q, TEXT[at[x]]) for x in [p] + neg]
        l = F.cross_entropy(m(P).view(B, 4), torch.zeros(B, dtype=torch.long)); l.backward(); torch.nn.utils.clip_grad_norm_(m.parameters(), 1.); [g.__setitem__("lr", lr * min(1, (s + 1) / 6) * (1 - .9 * s / steps)) for g in o.param_groups]; o.step(); o.zero_grad()
    return m
def search(m, qs, rank=None, k=12):
    R = (m.vec([ASK + q for q in qs]) @ m.vec(TEXT).T).argsort(1, descending=True)[:, :k].tolist()
    return R if rank is None else [[c[i] for i in rank.vec([(q, TEXT[i]) for i in c]).argsort(descending=True)] for q, c in zip(qs, R)]
def first(R, T, k=1): return sum(any(IDS[i] in (p if isinstance(p, set) else {p}) for i in c[:k]) for c, (_, p) in zip(R, T)) / len(T)
if __name__ == "__main__":
    D = desk(0) + usable(written()); H = careful(mine(Enc(), D), D)[0]; old, new, r0, r1 = Enc(), keep("g24h", None), Enc("reranker"), keep("rank1", lambda m: train_rank(m, D, H)); E = (("in-house words", desk(1)), ("new combinations", desk(2)), ("55 ordinary", NORMAL)); print("right passage in first place     | " + " | ".join(f"{n:>16}" for n, _ in E))
    for n, m, k in (("search only, from the shelf", old, None), ("search only, trained", new, None), ("+ reranker from the shelf", old, r0), ("trained search + old reranker", new, r0), ("old search + trained reranker", old, r1), ("both trained", new, r1)): print(f"{n:32} | " + " | ".join(f"{first(search(m, [q for q, _ in T], k), T):16.0%}" for _, T in E), flush=True)
