# Purpose: checking an answer before it goes out. Three detectors on 51 answers, 14 of them wrong: are all numbers in the source? Does a reranker think answer and source fit? Does a language model say "supported"? How many wrong ones do they catch, how many right ones do they block?
import re, numpy as np
from lab import p_yes, rerank
from rag import KNOWN, answer, refused, right, search
num = lambda t: {x.replace(",", "") for x in re.findall(r"\d[\d,]*", t)} | {str(k) for k, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split()) if re.search(rf"\b{w}\b", t.lower())}
rows = []
for q, pat, src, _ in KNOWN:
    H = search(q); a = answer(q, H)
    if refused(a): continue                                                   # "I don't know" doesn't claim anything
    text = "\n".join(h[3] for h in H); fit = float(rerank(f"{q} {a}", [f"{h[2]}: {h[3]}" for h in H]).max()); sup = p_yes(f"Source:\n{text}\n\nStatement: {a}\n\nIs the statement fully supported by the source? Reply only yes or no.")
    rows.append((right(a, pat), num(a) <= num(text), fit, sup, q, a))
ok = np.array([r[0] for r in rows]); print(f"{len(rows)} answers that claim something: {ok.sum()} right, {(~ok).sum()} wrong\n{'':34} catches wrong ones | blocks right ones")
def show(name, good): good = np.array(good); print(f"{name:34} {(~good & ~ok).sum():9} of {(~ok).sum():2} | {(~good & ok).sum():10} of {ok.sum()}")
show("every number is in the sources", [r[1] for r in rows]); fit, sup = (np.array([r[k] for r in rows]) for k in (2, 3))
for name, s in (("reranker: answer fits a source", fit), ("LLM: “fully supported?”", sup)): t = np.quantile(s[ok], .1); show(name + " *", s > t)
show("all three together", [r[1] and r[2] > np.quantile(fit[ok], .1) and r[3] > np.quantile(sup[ok], .1) for r in rows]); print("* limit set so that about 10% of the right ones are blocked\n\nwrong, but every number is in the sources:"); [print(f"  {r[4][:52]:52} → {r[5][:80]}") for r in rows if not r[0] and r[1]][:5]
