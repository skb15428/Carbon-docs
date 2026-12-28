# Purpose: improving step by step, and measuring after each step: throw out old versions, show customers only what's meant for them, two other prompts, fewer passages. Not every sensible idea helps.
import re, numpy as np
from lab import ask, embed
from shop import DOCS, Q, refused, right
from rag_first import P, V, answer                                            # the program above
known = [x for x in Q if x[2] and x[3] != "staff"]; none = [x for x in Q if not x[2]] + [x for x in Q if x[3] == "staff"]                       # for a customer the staff questions have no answer
latest = {}                                                                   # returns-2025 and returns-2026 are the same document: only the newest counts
for d, (title, date, group, _) in DOCS.items(): b = re.sub(r"-20\d\d$", "", d); latest[b] = max(latest.get(b, (date, d)), (date, d))
new = np.array([latest[re.sub(r"-20\d\d$", "", p[1])][1] == p[1] for p in P]); public = np.array([DOCS[p[1]][2] == "all" for p in P])
def search(q, k, ok): s = np.where(ok, V @ embed([q], kind="query")[0], -9); return [P[i] for i in np.argsort(-s)[:k]]
def strict(question, hits):                                                   # sounds sensible, but frightens a small model
    src = "\n".join(f"<source id={i + 1} title=\"{DOCS[d][0]}: {h}\">\n{t}\n</source>" for i, (_, d, h, t) in enumerate(hits))
    return ask(f"{src}\n\nA customer asks: {question}\nFind the sentence or table row in the sources that answers this, then answer in one short sentence with the exact numbers. Only if no source is about it: I don't know.", "You answer questions of customers of the shop Kaveri Home from the given sources.", max_tokens=80)
def twice(question, hits):                                                    # the question before and after the sources, the rule for "I don't know" in the system prompt
    src = "\n\n".join(f"[{i + 1}] {DOCS[d][0]}: {h}\n{t}" for i, (_, d, h, t) in enumerate(hits))
    return ask(f"Question: {question}\n\nSources:\n{src}\n\nQuestion: {question}\nAnswer in one short sentence with the exact numbers from the sources.", "You are the assistant of the shop Kaveri Home. Answer only from the sources. If the sources are about something else, say: I don't know.", max_tokens=80)
print("                                       right of", len(known), "| refused rightly of", len(none), "| saw staff documents")
for name, ok, k, f in (("baseline, 4 passages", new | True, 4, answer), ("+ only the newest version", new, 4, answer), ("+ only public documents", new & public, 4, answer), ("  prompt A: very strict", new & public, 4, strict), ("+ prompt B: question twice", new & public, 4, twice), ("  the same with 2 passages", new & public, 2, twice)):
    A = [f(x[0], search(x[0], k, ok)) for x in known]; B = [f(x[0], search(x[0], k, ok)) for x in none]; leak = sum(any(DOCS[h[1]][2] != "all" for h in search(x[0], k, ok)) for x in known + none)
    print(f"{name:32} {sum(right(a, x[1]) for a, x in zip(A, known)):8} | {sum(map(refused, B)):20} | {leak:4} questions")
