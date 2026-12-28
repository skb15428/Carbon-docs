# Purpose: which number points to which repair? Seven defects are built into a working RAG system on purpose, one at a time. Then all metrics are measured again: each defect leaves its own trace, and one leaves none at all.
import re, numpy as np
from lab import ask, rerank
from a93_1 import ID, ndcg, recall, rr
from a93_3 import nums
from evalset import ITEMS, mark, plain
from rag import P, SYSTEM, answer, scores, sources
from shop import refused
KNOWN = [x for x in ITEMS if x["kind"] != "should refuse"]; ORDER = {x["q"]: [int(i) for i in np.argsort(-scores(x["q"]))[:20]] for x in ITEMS}; GONE = set(np.random.default_rng(1).choice(len(P), 35, replace=False).tolist())
def old_prices(h): return [(i, d, t, re.sub(r"\b(\d)(\d*)\b(?=[^|\n]* (?:days|rupees|years|months))", lambda m: str(int(m[1]) % 9 + 1) + m[2], x)) for i, d, t, x in h]          # an outdated copy: every deadline and price is a different one
def strict(q, h): return ask(f"Question: {q}\n\nSources:\n{sources(h)}\n\nQuestion: {q}\nOnly answer if a source contains exactly the words of the question. If in doubt, say: I don't know.", SYSTEM, max_tokens=80)
DEFECT = {  # name: (which passages, in which order; how is the answer written; what happens to the texts)
    "healthy": (lambda q: ORDER[q], answer, None), "a third of the passages isn’t in the index": (lambda q: [i for i in ORDER[q] if i not in GONE], answer, None), "order of the first four turned round": (lambda q: ORDER[q][:4][::-1] + ORDER[q][4:], answer, None),
    "no rule “only from the sources”": (lambda q: ORDER[q], plain, None), "prompt too strict": (lambda q: ORDER[q], strict, None), "answer cut off after 8 tokens": (lambda q: ORDER[q], lambda q, h: answer(q, h, max_tokens=8), None), "handbook out of date": (lambda q: ORDER[q], answer, old_prices)}
def measure(name):
    order, write, change = DEFECT[name]; R = []
    for x in ITEMS: got = order(x["q"]); h = [P[i] for i in got[:4]]; h = change(h) if change else h; a = write(x["q"], h); want = {ID[w] for w in x["where"]} if x["kind"] != "should refuse" else set(); R.append((x, got, want, a, h))
    K = [r for r in R if r[2]]; says = [r for r in K if not refused(r[3])]
    return {"recall@4": np.mean([recall(g, w, 4) for _, g, w, *_ in K]), "MRR": np.mean([rr(g, w) for _, g, w, *_ in K]), "faithful": np.mean([nums(a) <= nums(sources(h)) for *_, a, h in says]), "relevant": np.mean([rerank(x["q"], [a])[0] > .5 for x, _, _, a, _ in says]),
            "refuses rightly": np.mean([refused(r[3]) for r in R if not r[2]]), "needlessly": np.mean([refused(r[3]) for r in K]), "RIGHT": np.mean([mark(x, a) for x, _, _, a, _ in R])}
if __name__ == "__main__":
    M = {n: measure(n) for n in DEFECT}; keys = list(M["healthy"]); print(f"{'':42}" + " | ".join(keys)); [print(f"{n:42}" + " | ".join(f"{m[k]:{len(k)}.0%}" for k in keys)) for n, m in M.items()]
    print("\nwhat moved by more than 8 points against “healthy”:"); [print(f"  {n:42} " + (", ".join(f"{k} {100 * (m[k] - M['healthy'][k]):+.0f}" for k in keys[:-1] if abs(m[k] - M['healthy'][k]) > .08) or "nothing!") + f"   (right {100 * (m['RIGHT'] - M['healthy']['RIGHT']):+.0f})") for n, m in list(M.items())[1:]]
