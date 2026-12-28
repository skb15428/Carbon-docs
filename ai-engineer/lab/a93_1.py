# Purpose: how good is the search? Recall, precision, MRR and nDCG in one line each, then measured: five searches, 51 questions whose right passage is known. Which number tells which searches apart?
import math, re, numpy as np
from collections import Counter
from lab import embed, rerank
from rag import KNOWN, P, PUBLIC, TEXTS
ID = {p[0]: i for i, p in enumerate(P)}; QS = [(q, {ID[w] for w in where}) for q, _, where, _ in KNOWN]
def recall(got, want, k): return len(set(got[:k]) & want) / len(want)          # how many of the right ones are there?
def precision(got, want, k): return len(set(got[:k]) & want) / k               # how many of those shown are right?
def rr(got, want): return next((1 / (i + 1) for i, g in enumerate(got) if g in want), 0.)      # 1st place 1, 2nd 1/2, 3rd 1/3 …; the average is the MRR
def ndcg(got, gain, k): dcg = sum(gain.get(g, 0) / math.log2(i + 2) for i, g in enumerate(got[:k])); best = sum(v / math.log2(i + 2) for i, v in enumerate(sorted(gain.values(), reverse=True)[:k])); return dcg / best if best else 0.         # gains by place, compared with the best possible order
def gains(want): docs = {P[i][1] for i in want}; return {i: 3 if i in want else 1 for i in range(len(P)) if i in want or (P[i][1] in docs and PUBLIC[i])}        # right passage 3 points, another one of the same document 1
W = lambda t: re.findall(r"[a-z0-9]+", t.lower()); D = [Counter(W(t)) for t in TEXTS]; DF = Counter(w for d in D for w in d); AVG = np.mean([sum(d.values()) for d in D])
def words(q): return np.array([sum(math.log(1 + (len(D) - DF[w] + .5) / (DF[w] + .5)) * d[w] * 2.2 / (d[w] + 1.2 * (.25 + .75 * sum(d.values()) / AVG)) for w in set(W(q)) if w in d) if ok else -9 for d, ok in zip(D, PUBLIC)])
V = {m: embed(TEXTS, m) for m in ("bge", "minilm")}; vec = lambda m: lambda q: np.where(PUBLIC, V[m] @ embed([q], m, kind="query")[0], -9.); order = lambda s: list(np.argsort(-s))
def both(q): a, b = order(vec("bge")(q))[:20], order(words(q))[:20]; r = Counter({i: 1 / (60 + n) for n, i in enumerate(a)}); r.update({i: 1 / (60 + n) for n, i in enumerate(b)}); return [i for i, _ in r.most_common()]
def again(q): c = both(q)[:15]; s = rerank(q, [TEXTS[i] for i in c]); return [c[i] for i in np.argsort(-s)]
SEARCH = {"vectors, small model (MiniLM)": lambda q: order(vec("minilm")(q)), "vectors (bge)": lambda q: order(vec("bge")(q)), "word index (BM25)": lambda q: order(words(q)), "both together": both, "both + reranker": again}
if __name__ == "__main__":
    print(f"{len(QS)} questions, {int(PUBLIC.sum())} passages\n{'':32} recall@1 | recall@4 | precision@4 |  MRR | nDCG@4")
    for n, f in SEARCH.items(): G = [(f(q), w) for q, w in QS]; print(f"{n:32} {np.mean([recall(g, w, 1) for g, w in G]):8.0%} | {np.mean([recall(g, w, 4) for g, w in G]):8.0%} | {np.mean([precision(g, w, 4) for g, w in G]):11.0%} | {np.mean([rr(g, w) for g, w in G]):.2f} | {np.mean([ndcg(g, gains(w), 4) for g, w in G]):.2f}")
    print("\nvectors (bge), more and more passages:"); G = [(SEARCH["vectors (bge)"](q), w) for q, w in QS]; [print(f"  {k:2} passages: recall {np.mean([recall(g, w, k) for g, w in G]):4.0%}, precision {np.mean([precision(g, w, k) for g, w in G]):4.0%}") for k in (1, 2, 4, 8, 20)]
    print("\nby hand: right passages are a and c, found: b a d c"); g, w = list("badc"), {"a", "c"}; print(f"  recall@1 {recall(g, w, 1):.2f}, recall@4 {recall(g, w, 4):.2f}, precision@4 {precision(g, w, 4):.2f}, 1/place {rr(g, w):.2f}, nDCG@4 {ndcg(g, {'a': 1, 'c': 1}, 4):.2f}")
