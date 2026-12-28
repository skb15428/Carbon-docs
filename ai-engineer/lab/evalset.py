# evalset.py: the shop's assistant in seven versions, a set of 60 questions, and a marker. Material for the pages about evals. Every answer comes from the tiny model and is kept on disk, so an eval over all questions takes seconds the second time.
import re
from lab import ask, rerank
from rag import KNOWN, NONE, answer, found, scores, search, sources, P
from shop import Q, refused, right
ITEMS = [{"id": i, "q": q, "want": w, "where": d, "kind": "should refuse" if (q, w, d, k) in NONE else {"plain": "everyday", "table": "table", "code": "code and number", "two sources": "two sources"}[k]} for i, (q, w, d, k) in enumerate(Q)]
def plain(q, hits, extra="", system="You are a helpful assistant.", n=80): return ask(f"Sources:\n{sources(hits)}\n\nQuestion: {q}{extra}", system, max_tokens=n)
def reranked(q, k=2): c = search(q, 12); s = rerank(q, [f"{h}\n{t}" for _, _, h, t in c]); return [c[i] for i in (-s).argsort()[:k]]
VERSIONS = {"v1 first try": lambda q: plain(q, search(q, 4)), "v2 + “only from the sources”": lambda q: answer(q, search(q, 4)), "v3 + 8 passages": lambda q: answer(q, search(q, 8)), "v4 + only 2 passages": lambda q: answer(q, search(q, 2)), "v5 + reranker": lambda q: answer(q, reranked(q)),
            "v6 + refuses when nothing fits": lambda q: answer(q, search(q, 2)) if scores(q).max() > .62 else "I don't know.", "v7 + polite": lambda q: ask(f"Question: {q}\n\nSources:\n{sources(search(q, 2))}\n\nQuestion: {q}\nAnswer in a warm, friendly tone with the exact numbers from the sources.", "You are the friendly assistant of the shop Kaveri Home. Answer only from the sources. If the sources are about something else, say: I don't know.", max_tokens=110)}
def mark(item, a): return refused(a) if item["kind"] == "should refuse" else right(a, item["want"]) and not refused(a)
def run(version, items=ITEMS): f = VERSIONS[version] if isinstance(version, str) else version; return [{**x, "answer": (a := f(x["q"]).strip()), "ok": bool(mark(x, a))} for x in items]
if __name__ == "__main__":
    kinds = list(dict.fromkeys(x["kind"] for x in ITEMS)); print(f"{len(ITEMS)} questions: " + ", ".join(f"{sum(x['kind'] == k for x in ITEMS)} {k}" for k in kinds)); print(f"{'':34} right | " + " | ".join(kinds))
    for v in VERSIONS: R = run(v); print(f"{v:34} {sum(r['ok'] for r in R):3} = {sum(r['ok'] for r in R) / len(R):4.0%} | " + " | ".join(f"{sum(r['ok'] for r in R if r['kind'] == k):{len(k)}}" for k in kinds))
