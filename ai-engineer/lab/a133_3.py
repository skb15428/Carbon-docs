# Purpose: hard negatives: passages that look right and aren't. We let the old model search and take what it puts in front of the right one. But careful: some of those “wrong” ones are right as well. The reranker sorts them out.
import numpy as np
from lab import rerank
from finder import IDS, TEXT, Enc, desk, places
def mine(m, D, k=8):          # question → the wrong passages among the first k, best first
    R = places(m, [q for q, _ in D]); return {q: [IDS[i] for i in R[j, :k] if IDS[i] != p][:4] for j, (q, p) in enumerate(D)}
def careful(H, D, gap=1.):          # throw out negatives that the reranker likes nearly as much as the right passage
    at = {p: i for i, p in enumerate(IDS)}; out, gone = {}, []
    for q, p in D:
        s = rerank(q, [TEXT[at[p]]] + [TEXT[at[h]] for h in H[q]]); out[q] = [h for h, x in zip(H[q], s[1:]) if x < s[0] - gap] or [h for h, x in zip(H[q], s[1:])][-1:]; gone += [(q, p, h) for h, x in zip(H[q], s[1:]) if x >= s[0] - gap]
    return out, gone
if __name__ == "__main__":
    from a133_2 import usable, written
    m, D = Enc(), usable(written()); H = mine(m, D); q, p = D[0]; print(f"“{q}”\n   right: {p}\n   hard negatives: {', '.join(H[q])}")
    r = np.random.default_rng(0); at = {x: i for i, x in enumerate(IDS)}; V = m.vec(TEXT); Q = m.vec(["Represent this sentence for searching relevant passages: " + x for x, _ in D]); sim = lambda F: np.mean([float(Q[j] @ V[at[F(j)]]) for j in range(len(D))]); print(f"\nsimilarity with the question: right passage {sim(lambda j: D[j][1]):.2f}, hard negative {sim(lambda j: H[D[j][0]][0]):.2f}, any other {sim(lambda j: IDS[r.integers(len(IDS))]):.2f}")
    C, gone = careful(H, D); n = sum(map(len, H.values())); print(f"\n{n} hard negatives, {len(gone)} of them ({len(gone) / n:.0%}) the reranker likes about as much as the right one → out. For example:"); [print(f"   “{q}”\n      right: {p}, “wrong”: {h}") for q, p, h in gone[:40:14]]
