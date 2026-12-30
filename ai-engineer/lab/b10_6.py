# Purpose: solution to the exercise: one Search class with adding, deleting and a filter, hybrid with RRF. Deleted texts are never found again, even before the index is rebuilt.
import numpy as np
from collections import Counter, defaultdict
from b10_1 import words
from b10_4 import rrf
from lab import embed
class Search:
    def __init__(s): s.texts, s.tags, s.V, s.post, s.len, s.gone = [], [], np.zeros((0, 384), np.float32), defaultdict(dict), [], set()
    def add(s, texts, tags):
        V = embed(texts); s.V = np.vstack([s.V, V])
        for t, g in zip(texts, tags):
            i = len(s.texts); s.texts.append(t); s.tags.append(g); c = Counter(words(t)); s.len.append(sum(c.values()))
            for w, n in c.items(): s.post[w][i] = n
        return list(range(len(s.texts) - len(texts), len(s.texts)))
    def delete(s, i): s.gone.add(i)          # a tombstone: cheap now, cleaned up later
    def bm25(s, q, k1=1.5, b=.75):
        N, L = len(s.texts), np.array(s.len); A = L.mean(); out = np.zeros(N)
        for w in words(q):
            p = s.post.get(w, {}); d = np.array(list(p), int); f = np.array(list(p.values()))
            if len(d): out[d] += np.log(1 + (N - len(d) + .5) / (len(d) + .5)) * f * (k1 + 1) / (f + k1 * (1 - b + b * L[d] / A))
        return out
    def find(s, q, k=5, only=None):
        ok = np.array([i not in s.gone and (only is None or s.tags[i] == only) for i in range(len(s.texts))]); f = rrf(s.bm25(q), s.V @ embed([q], kind="query")[0]); f[~ok] = -np.inf; return [int(i) for i in np.argsort(-f)[:k] if ok[i]]
if __name__ == "__main__":
    S = Search(); a = S.add(["Refunds reach your card within 7 days.", "Gift cards are valid for 12 months.", "Staff only: approve refunds over ₹20,000."], ["all", "all", "staff"]); print(S.find("how long does a refund take?"))
    assert S.find("approve refund", only="all")[0] == 0 and 2 not in S.find("approve big refunds", only="all"); S.delete(0); assert 0 not in S.find("refund card days"); b = S.add(["Refunds reach your card within 5 working days."], ["all"]); assert S.find("refund card days")[0] == b[0]; print("everything right")
