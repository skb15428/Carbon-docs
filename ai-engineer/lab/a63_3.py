# Purpose: letting a language model sort: one question per passage ("does it contain the answer?"), or all ten at once ("which one is best?"). Compared with the small reranker: places, calls and time.
import re, time, numpy as np
from lab import ask, p_yes, rerank
from a62_2 import place, rrf
from a62_1 import BM25
from rag import KNOWN, P, PUBLIC, TEXTS, V, embed
bm = BM25(TEXTS); hide = lambda s: np.where(PUBLIC, s, -9.); N = 10; gold = [[i for i, p in enumerate(P) if p[0] in x[2]] for x in KNOWN]; H = [rrf(hide(bm.scores(x[0])), hide(V @ embed([x[0]], kind="query")[0])) for x in KNOWN]; T = [np.argsort(-h)[:N] for h in H]
prompt = lambda q, i: f"Passage:\n{TEXTS[i]}\n\nQuestion: {q}\n\nDoes the passage contain the answer to the question? Reply only yes or no."
def by_word(q, top): return [float(ask(prompt(q, i), max_tokens=3).lower().startswith("yes")) for i in top]
def by_probability(q, top): return [p_yes(prompt(q, i)) for i in top]         # not what it says, but how close it was: 0.02 or 0.45?
def all_at_once(q, top):
    listing = "\n\n".join(f"Passage {k + 1}:\n{TEXTS[i][:300]}" for k, i in enumerate(top)); t = ask(f"{listing}\n\nQuestion: {q}\n\nWhich passage answers the question best? Reply only with its number.", max_tokens=6)
    n = re.findall(r"\d+", t); return [float(bool(n) and k == int(n[0]) - 1) for k in range(N)]
def new_order(h, top, s): r = h - 1000.; r[top] = np.array(s) + h[top]; return r   # equal marks: the old order decides
print(f"{'':28} first | among 4 | 1/rank | calls per question"); 
for name, f, calls in (("merged list, untouched", None, 0), ("small reranker (22 million)", lambda q, t: rerank(q, [TEXTS[i] for i in t]), 1), ("LLM: yes or no, its word", by_word, N), ("LLM: yes or no, probability", by_probability, N), ("LLM: which of the ten?", all_at_once, 1)):
    r = [place(new_order(h, t, f(x[0], t)) if f else h, g) for x, h, t, g in zip(KNOWN, H, T, gold)]; print(f"{name:28} {sum(x == 1 for x in r):5} | {sum(x <= 4 for x in r):7} | {np.mean([1 / x for x in r]):6.2f} | {calls}")
y = [ask(prompt(x[0], i), max_tokens=3).lower().startswith("yes") for x, t in zip(KNOWN, T) for i in t]; print(f"\nthe small LLM says yes to {sum(y)} of {len(y)} passages")
from collections import Counter
said = Counter(int(np.argmax(s)) + 1 if any(s := all_at_once(x[0], t)) else 0 for x, t in zip(KNOWN, T)); print("its number when asked “which of the ten?”:", ", ".join(f"{n}: {c} times" for n, c in said.most_common(3)))
