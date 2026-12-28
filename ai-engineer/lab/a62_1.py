# Purpose: BM25, the classic keyword search, by hand: rare words count more, repeating a word counts less and less, long texts get a handicap. Then the full search over the shop's handbook.
import math, re, numpy as np
from collections import Counter
words = lambda t: re.findall(r"[a-z]+-?\d+|\d+|[a-z]+", t.lower())            # "MX-410" stays one word
class BM25:
    def __init__(s, texts, k1=1.2, b=.75): s.k1, s.b = k1, b; s.D = [Counter(words(t)) for t in texts]; s.L = np.array([sum(d.values()) for d in s.D]); s.avg = s.L.mean(); df = Counter(w for d in s.D for w in d); s.idf = {w: math.log(1 + (len(texts) - n + .5) / (n + .5)) for w, n in df.items()}
    def parts(s, q, i): return {w: s.idf[w] * (tf := s.D[i][w]) * (s.k1 + 1) / (tf + s.k1 * (1 - s.b + s.b * s.L[i] / s.avg)) for w in dict.fromkeys(words(q)) if s.D[i][w]}
    def scores(s, q): return np.array([sum(s.parts(q, i).values()) for i in range(len(s.D))])
if __name__ == "__main__":
    from rag import KNOWN, P, PUBLIC, TEXTS
    bm = BM25(TEXTS); q = "What does E2 mean on the MX-410?"; s = np.where(PUBLIC, bm.scores(q), -1); print(q)
    for i in np.argsort(-s)[:3]: print(f"  {s[i]:5.2f}  {P[i][0]:34}", "  ".join(f"{w} {x:.2f}" for w, x in sorted(bm.parts(q, i).items(), key=lambda z: -z[1])))
    print("how rare is a word?   ", "  ".join(f"{w}: {bm.idf[w]:.2f}" for w in ("the", "warranty", "mixer", "e2", "mx-410")))
    print("the same word 1, 2, 4, 20 times counts", "  ".join(f"{n * 2.2 / (n + 1.2):.2f}" for n in (1, 2, 4, 20)), "times")
    r = [next(k for k, i in enumerate(np.argsort(-np.where(PUBLIC, bm.scores(q), -1)), 1) if P[i][0] in src) for q, _, src, _ in KNOWN]; print(f"51 questions: right passage first {sum(x == 1 for x in r)}, among the first 4 {sum(x <= 4 for x in r)}, mean of 1/rank {np.mean([1 / x for x in r]):.2f}")
