# Purpose: a complete RAG system in 30 lines: cut, embed, search, answer with sources. And a first measurement: how many questions does the small model answer without reading, with the search, and with the perfect passage?
import re, sys, time, numpy as np
from lab import ask, embed
from shop import DOCS, Q, passages, refused, right
P = passages(); V = embed([f"{DOCS[d][0]}: {h}\n{t}" for _, d, h, t in P])     # indexing path: cut at the headings, title in front, one vector each
def search(question, k=4): s = V @ embed([question], kind="query")[0]; return [P[i] for i in np.argsort(-s)[:k]]
RULES = "You are the assistant of the shop Kaveri Home. Answer in one short sentence, only from the sources. If they do not contain the answer, reply exactly: I don't know."
def answer(question, hits):
    sources = "\n\n".join(f"[{i + 1}] {DOCS[d][0]} ({DOCS[d][1]}), {h}\n{t}" for i, (_, d, h, t) in enumerate(hits))
    return ask(f"Sources:\n{sources}\n\nQuestion: {question}", RULES, max_tokens=80)
if __name__ == "__main__":
    q = "How long do I have to send back a mixer?"; hits = search(q); print(q, "\n  found: ", [h[0] for h in hits], "\n  answer:", answer(q, hits)); known = [x for x in Q if x[2]]; none = [x for x in Q if not x[2]]
    found = [any(h[0] in x[2] for h in search(x[0])) for x in known]; print(f"\n{len(P)} passages, {len(Q)} questions. A right passage among the first 4: {sum(found)} of {len(known)}")
    def score(name, f): t = time.time(); a = [f(x) for x in known]; b = [f(x) for x in none]; print(f"{name:26} right {sum(right(y, x[1]) for x, y in zip(known, a)):2} of {len(known)} | “I don’t know” when nothing is there: {sum(map(refused, b))} of {len(none)}"); return a
    score("without reading", lambda x: ask(x[0], "You are the assistant of the shop Kaveri Home. Answer in one short sentence.", max_tokens=80)); a = score("RAG, 4 passages", lambda x: answer(x[0], search(x[0])))
    score("RAG, the perfect passage", lambda x: answer(x[0], [p for p in P if p[0] in x[2]] or search(x[0])))
    wrong = [(x[0], f, y) for x, f, y in zip(known, found, a) if not right(y, x[1])]; print("\nwrong answers:"); [print(f"  {'found    ' if f else 'NOT FOUND'} | {q[:60]:60} | {y[:90]}") for q, f, y in wrong[:14]]
