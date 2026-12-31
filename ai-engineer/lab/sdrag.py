# sdrag.py: the RAG system over the System Design pages, as one small module: BM25 plus bge dense search fused with reciprocal rank fusion, cross-encoder reranking (scores kept on disk), and an answer from the small model that must cite its sources by number. Used by build B33 after the search experiments.
import hashlib, json, math, os, re, time
from collections import Counter
import numpy as np
from lab import _run, ask, embed, rerank
from sdcorpus import chunks, load
SECS, QUESTIONS = load(); CH = chunks(SECS); DOCS = [f"{c['ctx']}: {c['text']}" for c in CH]
_tok = lambda s: re.findall(r"[a-z0-9]+", s.lower())
class _BM25:
    def __init__(self, texts, k1=1.5, b=.75):
        t = [Counter(_tok(x)) for x in texts]; self.len = np.array([sum(c.values()) for c in t]); self.avg = self.len.mean(); self.k1, self.b, self.n = k1, b, len(texts)
        df = Counter(w for c in t for w in c); self.idf = {w: math.log(1 + (self.n - d + .5) / (d + .5)) for w, d in df.items()}; self.post = {}
        for i, c in enumerate(t):
            for w, f in c.items(): self.post.setdefault(w, []).append((i, f))
    def scores(self, q):
        s = np.zeros(self.n)
        for w in set(_tok(q)):
            for i, f in self.post.get(w, []): s[i] += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
        return s
BM = _BM25(DOCS); V = embed(DOCS)
_CACHE = os.path.join(os.environ.get("LAB_MODELS", "models"), "cache", "sdrag_rerank.json")
_rr = json.load(open(_CACHE)) if os.path.exists(_CACHE) else {}
def _rerank(q, ids):
    k = hashlib.md5(json.dumps([q, ids]).encode()).hexdigest()
    if k not in _rr: _rr[k] = [float(x) for x in rerank(q, [DOCS[i] for i in ids])]; json.dump(_rr, open(_CACHE, "w"))
    return _rr[k]
def _query_vec(q, fresh):
    if not fresh: return embed([q], kind="query")[0]
    h = np.concatenate([x[:, 0] for x, _ in _run("bge", ["Represent this sentence for searching relevant passages: " + q], 1)])[0]   # no disk cache: real time
    return (h / np.linalg.norm(h)).astype(np.float32)
def search(q, k=4, pool=30, timings=None, fresh=False):
    """Returns [(chunk index, rerank score)] best first; timings, if given, receives ms per stage; fresh=True skips every disk cache (for timing a live service)."""
    t = time.perf_counter(); b = list(np.argsort(-BM.scores(q))[:50]); t1 = time.perf_counter()
    d = list(np.argsort(-(V @ _query_vec(q, fresh)))[:50]); t2 = time.perf_counter()
    s = Counter()
    for r in (b, d):
        for rank, i in enumerate(r): s[int(i)] += 1 / (61 + rank)
    top = [i for i, _ in s.most_common(pool)]; sc = [float(x) for x in rerank(q, [DOCS[i] for i in top])] if fresh else _rerank(q, top); t3 = time.perf_counter()
    if timings is not None: timings.update(bm25=(t1 - t) * 1e3, dense=(t2 - t1) * 1e3, rerank=(t3 - t2) * 1e3)
    return sorted(zip(top, sc), key=lambda x: -x[1])[:k]
SYSTEM = ("You answer questions about system design using only the numbered notes given. After every sentence put the number of the note it comes from, like [2]. "
          "If the notes don’t contain the answer, reply exactly: I can’t find that in the notes.")
def answer(q, hits, max_tokens=160):
    notes = "\n\n".join(f"[{n + 1}] {DOCS[i]}" for n, (i, _) in enumerate(hits))
    return ask(f"Notes:\n{notes}\n\nQuestion: {q}\nAnswer in two or three sentences, citing note numbers.", SYSTEM, max_tokens=max_tokens)
def sentences(text): return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip()) if s.strip()]
def cited(sentence): return [int(n) for n in re.findall(r"\[(\d+)\]", sentence)]
