# Purpose: hybrid search and reranking on the real document set: keyword search (BM25), dense search (bge embeddings), the two fused with reciprocal rank fusion, and a cross-encoder reranking the top 30. Scored on 200 held-out interview questions by whether a chunk from the right page comes back in the top 5, with time per query for each stage.
import math, random, re, time
from collections import Counter
import numpy as np
from lab import embed, rerank
from sdcorpus import chunks, load
secs, qs = load(); ch = chunks(secs)
tok = lambda s: re.findall(r"[a-z0-9]+", s.lower())
docs = [f"{c['ctx']}: {c['text']}" for c in ch]                                 # each chunk carries its page title and heading
class BM25:
    def __init__(self, texts, k1=1.5, b=.75):
        self.t = [Counter(tok(x)) for x in texts]; self.len = np.array([sum(c.values()) for c in self.t]); self.avg = self.len.mean(); self.k1, self.b = k1, b
        df = Counter(w for c in self.t for w in c); n = len(texts); self.idf = {w: math.log(1 + (n - d + .5) / (d + .5)) for w, d in df.items()}
        self.post = {}
        for i, c in enumerate(self.t):
            for w, f in c.items(): self.post.setdefault(w, []).append((i, f))
    def scores(self, q):
        s = np.zeros(len(self.t))
        for w in set(tok(q)):
            for i, f in self.post.get(w, []): s[i] += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
        return s
t0 = time.perf_counter(); bm = BM25(docs); t_bm = time.perf_counter() - t0
t0 = time.perf_counter(); V = embed(docs); t_emb = time.perf_counter() - t0
Vplain = embed([c["text"] for c in ch])                                         # the same chunks without title and heading
print(f"index: BM25 built in {t_bm:.1f} s; {len(docs):,} chunks embedded in {t_emb:.0f} s ({t_emb / len(docs) * 1000:.0f} ms each, kept on disk afterwards)")
leaked = {q["q"] for q in qs if any(q["q"].lower() in c["text"].lower() for c in ch if c["page"] == q["page"])}
evalset = random.Random(0).sample([q for q in qs if q["q"] not in leaked], 200)
def rrf(*rankings, k=60):
    s = Counter()
    for r in rankings:
        for rank, i in enumerate(r): s[i] += 1 / (k + rank + 1)
    return [i for i, _ in s.most_common()]
stats = {m: {"hit5": 0, "mrr": 0., "ms": 0.} for m in ("BM25", "dense, no headings", "dense", "hybrid (RRF)", "hybrid + rerank")}
def score(m, ranking, page, ms):
    pages = [ch[i]["page"] for i in ranking[:10]]; st = stats[m]
    st["hit5"] += page in pages[:5]; st["mrr"] += next((1 / (r + 1) for r, p in enumerate(pages) if p == page), 0); st["ms"] += ms
for q in evalset:
    t0 = time.perf_counter(); b = list(np.argsort(-bm.scores(q["q"]))[:50]); tb = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter(); qv = embed([q["q"]], kind="query")[0]; d = list(np.argsort(-(V @ qv))[:50]); td = (time.perf_counter() - t0) * 1000
    dp = list(np.argsort(-(Vplain @ qv))[:50])
    t0 = time.perf_counter(); h = rrf(b, d); th = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter(); top = h[:30]; r = [top[i] for i in np.argsort(-rerank(q["q"], [docs[i] for i in top]))]; tr = (time.perf_counter() - t0) * 1000
    score("BM25", b, q["page"], tb); score("dense, no headings", dp, q["page"], td); score("dense", d, q["page"], td)
    score("hybrid (RRF)", h, q["page"], tb + td + th); score("hybrid + rerank", r, q["page"], tb + td + th + tr)
n = len(evalset)
print(f"\n{n} held-out questions (the {len(leaked)} found word for word in the index left out); a hit = a chunk from the question’s page")
print(f"{'method':22} {'right page in top 5':>20} {'MRR@10':>7} {'ms a query':>11}")
for m, st in stats.items(): print(f"{m:22} {st['hit5'] / n:20.0%} {st['mrr'] / n:7.3f} {st['ms'] / n:11.0f}")
