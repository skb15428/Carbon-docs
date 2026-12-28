# Purpose: how good is the judge, measured against people? 180 real answers of three versions, marked by the reliable check from page 89. On the first 60 the judge is measured: how many good ones does it let through, how many bad ones does it catch? With these two numbers its pass rate on the other 120 is corrected.
import numpy as np
from evalset import run
from lab import p_yes
from rag import P
from shop import DOCS
TEXT = {p[0]: f"{DOCS[p[1]][0]}: {p[2]}\n{p[3]}" for p in P}; judge = lambda r: p_yes(f"Source:\n{TEXT[r['where'][0]] if r['where'] and r['kind'] != 'should refuse' else '(nothing about this: the right answer is “I don’t know”)'}\n\nQuestion: {r['q']}\nAnswer: {r['answer']}\n\nIs the answer correct according to the source? Reply yes or no.")
D = {v: run(v) for v in ("v2 + “only from the sources”", "v1 first try", "v7 + polite")}; S = {v: np.array([judge(r) for r in R]) for v, R in D.items()}; Y = {v: np.array([r["ok"] for r in R]) for v, R in D.items()}
v0 = next(iter(D)); s, y = S[v0], Y[v0]; po = lambda a, b: (a == b).mean(); pe = lambda a, b: a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean()); kappa = lambda a, b: (po(a, b) - pe(a, b)) / max(1e-9, 1 - pe(a, b))
print(f"60 marked answers of version 2, {y.sum()} good\n{'judge says good from':22} lets good ones through | catches bad ones | agrees | kappa"); best = max(np.unique(s), key=lambda t: (s >= t)[y].mean() + (s < t)[~y].mean())
for t, n in ((.5, "0.50 (“yes”)"), (np.quantile(s, .15), "a bit stricter"), (best, f"{best:.4f} (best limit)")): p = s >= t; print(f"{n:22} {p[y].mean():22.0%} | {(~p[~y]).mean():16.0%} | {po(p, y):6.0%} | {kappa(p, y):.2f}")
tpr, fpr = (s >= best)[y].mean(), (s >= best)[~y].mean(); print(f"\ntwo versions nobody has marked by hand yet, 60 answers each\n{'version':16} judge says | corrected | really")
for v in list(D)[1:]: raw = (S[v] >= best).mean(); print(f"{v:16} {raw:10.0%} | {min(1, max(0, (raw - fpr) / (tpr - fpr))):9.0%} | {Y[v].mean():6.0%}")
print(f"\ncorrected = (what the judge says − {fpr:.2f}) / ({tpr:.2f} − {fpr:.2f}). Why does it go wrong here? The judge makes other mistakes with other versions:")
for v in D: q = S[v] >= best; print(f"  {v:28} lets {q[Y[v]].mean():4.0%} of the good and {q[~Y[v]].mean():4.0%} of the bad ones through")
rng = np.random.default_rng(0)
def sim(n, t=.9, f=.2, true=.65):                                             # a judge whose mistakes stay the same: how exact is the corrected number with n marked answers?
    y = rng.random((4000, n)) < .7; o = np.where(y, rng.random((4000, n)) < t, rng.random((4000, n)) < f); a, c = (o & y).sum(1) / y.sum(1), (o & ~y).sum(1) / (~y).sum(1); w = rng.random((4000, 1000)) < true; raw = np.where(w, rng.random((4000, 1000)) < t, rng.random((4000, 1000)) < f).mean(1); x = (raw - c) / (a - c); return raw.mean(), np.quantile(x, .05), np.quantile(x, .95)
print("\nif the mistakes stay the same (judge lets 90% of good and 20% of bad ones through, really 65%):"); [print(f"  {n:4} marked by hand: judge says {r:.0%}, corrected {a:.0%} to {b:.0%} (90% of cases)") for n in (50, 100, 300) for r, a, b in [sim(n)]]
