# Purpose: step 4: putting both lists together. Adding the scores fails because they're on different scales; reciprocal rank fusion only uses the places. Measured on the shop's questions and on 200 part numbers.
import numpy as np
from b10_1 import Index
from b10_2 import bm25
from lab import embed
from rag import KNOWN, P, TEXTS
def places(s): r = np.empty(len(s), int); r[np.argsort(-s, kind="stable")] = np.arange(1, len(s) + 1); return r
def rrf(*S, k=60, w=None): return sum((1 if w is None else w[j]) / (k + places(s)) for j, s in enumerate(S))
def scaled(s): return (s - s.min()) / (s.max() - s.min() + 1e-9)
def hit(s, want, k=5): return any(P[i][0] in want for i in np.argsort(-s)[:k])
if __name__ == "__main__":
    ix = Index(TEXTS); V = embed(TEXTS); Q = [x[0] for x in KNOWN]; E = embed(Q, kind="query"); B = [bm25(ix, q) for q in Q]; C = [V @ e for e in E]; print(f"scores for one question: BM25 from 0 to {B[0].max():.1f}, vectors from {C[0].min():.2f} to {C[0].max():.2f}")
    ways = {"BM25": lambda b, c: b, "vectors": lambda b, c: c, "scores added": lambda b, c: b + c, "scaled to 0..1, added": lambda b, c: scaled(b) + scaled(c), "RRF, k = 60": lambda b, c: rrf(b, c), "RRF, vectors count 3 ×": lambda b, c: rrf(b, c, w=(1, 3))}
    kinds = sorted(set(x[3] for x in KNOWN)); print(f"\nright text among the first 5, {len(Q)} questions:   " + "   ".join(f"{k} ({sum(x[3] == k for x in KNOWN)})" for k in kinds))
    for n, f in ways.items(): h = [hit(f(b, c), x[2]) for b, c, x in zip(B, C, KNOWN)]; print(f"   {n:24} {np.mean(h):4.0%}   " + "   ".join(f"{np.mean([y for y, x in zip(h, KNOWN) if x[3] == k]):>{len(k) + 4}.0%}" for k in kinds))
    r = np.random.default_rng(0); kinds = ["steel bolt", "rubber seal", "copper coil", "plastic cap", "glass lid", "bearing ring", "carbon brush", "fuse holder"]; codes = r.choice(9000, 200, replace=False) + 1000; parts = [f"Part P-{c}: {kinds[i % 8]} for the housing, in stock." for i, c in enumerate(codes)]; jx, W = Index(parts), embed(parts); F = embed([f"Is P-{c} in stock?" for c in codes], kind="query")
    print("\n200 part numbers, the right one first:", "   ".join(f"{n} {np.mean([np.argmax(f(bm25(jx, f'Is P-{c} in stock?'), W @ F[i])) == i for i, c in enumerate(codes)]):.0%}" for n, f in (("BM25", ways["BM25"]), ("vectors", ways["vectors"]), ("RRF", ways["RRF, k = 60"]), ("RRF 3 ×", ways["RRF, vectors count 3 ×"]))))
