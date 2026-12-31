# Purpose: step 3: a debugging mock. "Search quality dropped after a refactor": a BM25 retriever over the System Design pages with three bugs planted, as in a real refactor. Reproduce with a tiny test, find one bug at a time, and score after each fix on the same 200 held-out questions as build B33, until it matches B33's 65%.
import math, random, re
from collections import Counter
import numpy as np
from sdcorpus import chunks, load
secs, qs = load(); ch = chunks(secs); docs = [f"{c['ctx']}: {c['text']}" for c in ch]
leaked = {q["q"] for q in qs if any(q["q"].lower() in c["text"].lower() for c in ch if c["page"] == q["page"])}
evalset = random.Random(0).sample([q for q in qs if q["q"] not in leaked], 200)            # the same 200 questions as B33
index_tok = lambda s: re.findall(r"[a-z0-9]+", s.lower())
class Search:                                                                  # the refactored retriever; `fixed` says which bugs are fixed
    def __init__(self, texts, fixed=(), k1=1.5, b=.75):
        self.fixed = set(fixed); t = [Counter(index_tok(x)) for x in texts]; self.len = np.array([sum(c.values()) for c in t]); self.avg = self.len.mean(); self.k1, self.b, n = k1, b, len(texts)
        df = Counter(w for c in t for w in c)
        self.idf = {w: math.log(1 + (n - d + .5) / (d + .5)) if "idf" in self.fixed else math.log(1 + (d + .5) / (n - d + .5)) for w, d in df.items()}   # bug 2: the fraction upside down
        self.post = {}
        for i, c in enumerate(t):
            for w, f in c.items(): self.post.setdefault(w, []).append((i, f))
    def query_tok(self, q): return index_tok(q) if "case" in self.fixed else re.findall(r"\w+", q)          # bug 3: queries keep their capitals, the index doesn't
    def scores(self, q):
        s = np.zeros(len(self.len))
        for w in set(self.query_tok(q)):
            for i, f in self.post.get(w, []): s[i] += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
        return s
    def top(self, q, k=10): s = self.scores(q); return list(np.argsort(-s)[:k]) if "order" in self.fixed else list(np.argsort(s)[:k])   # bug 1: lowest scores first
def evaluate(m):
    hit = mrr = 0
    for q in evalset:
        pages = [ch[i]["page"] for i in m.top(q["q"])]; hit += q["page"] in pages[:5]; mrr += next((1 / (r + 1) for r, p in enumerate(pages) if p == q["page"]), 0)
    return hit / len(evalset), mrr / len(evalset)
rnd = random.Random(1); probe = rnd.sample(range(len(docs)), 20); rare, common = "memcached", "the"
TESTS = {"a chunk's own text finds it first": lambda m: sum(m.top(docs[i], 1)[0] == i for i in probe) == len(probe),
         "a rare word weighs more than 'the'": lambda m: m.idf.get(rare, 0) > m.idf[common],
         "'Redis' and 'redis' give the same results": lambda m: m.top("How does Redis persist data?") == m.top("how does redis persist data?")}
print(f"{len(docs):,} chunks, {len(evalset)} held-out questions; B33's BM25 got 65% right page in the top 5, MRR 0.527")
for fixed, what in (((), "after the refactor"), (("order",), "fix 1: sort highest first"), (("order", "idf"), "fix 2: idf the right way up"), (("order", "idf", "case"), "fix 3: one tokenizer for both")):
    m = Search(docs, fixed); h, r = evaluate(m); fails = [t for t, f in TESTS.items() if not f(m)]
    print(f"{what:32} top 5 {h:4.0%}   MRR {r:.3f}   failing tests: {len(fails)}" + (f" ({'; '.join(fails)})" if fails else ""))
print("the method: reproduce with a tiny test, check one stage at a time (tokens, weights, scores, order), fix one thing, re-score, keep the test")
