# rag.py: search and answer over the shop's handbook, in the version that did best on page 59. Used by the later pages.
import re, numpy as np
from lab import ask, embed
from shop import DOCS, Q, passages, refused, right
P = passages(); TEXTS = [f"{DOCS[d][0]}: {h}\n{t}" for _, d, h, t in P]; V = embed(TEXTS); PUBLIC = np.array([DOCS[p[1]][2] == "all" and p[1] != "returns-2025" for p in P])
KNOWN, NONE = [x for x in Q if x[2] and x[3] != "staff"], [x for x in Q if not x[2]] + [x for x in Q if x[3] == "staff"]                     # what a customer may know, and what they shouldn't get an answer to
def scores(question): return np.where(PUBLIC, V @ embed([question], kind="query")[0], -9.)
def search(question, k=4): return [P[i] for i in np.argsort(-scores(question))[:k]]
def sources(hits): return "\n\n".join(f"[{i + 1}] {DOCS[d][0]}: {h}\n{t}" for i, (_, d, h, t) in enumerate(hits))
SYSTEM = "You are the assistant of the shop Kaveri Home. Answer only from the sources. If the sources are about something else, say: I don't know."
def answer(question, hits, max_tokens=80): return ask(f"Question: {question}\n\nSources:\n{sources(hits)}\n\nQuestion: {question}\nAnswer in one short sentence with the exact numbers from the sources.", SYSTEM, max_tokens=max_tokens)
def found(question, hits, want): return any(h[0] in want for h in hits)
