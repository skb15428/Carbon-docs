# Purpose: what's left of it in the end? Right answers with and without the second look, and a second use of its marks: noticing that nothing fits, so that the assistant says "I don't know" without asking the language model at all.
import numpy as np
from lab import rerank
from a63_1 import bm, hide, rrf, second_look
from rag import KNOWN, NONE, P, PUBLIC, TEXTS, V, answer, embed, refused, right
def merged(q): return rrf(hide(bm.scores(q)), hide(V @ embed([q], kind="query")[0]))
first = {x[0]: merged(x[0]) for x in KNOWN + NONE}; look = {q: second_look(q, s, 20) for q, s in first.items()}; top = lambda s, k: [P[i] for i in np.argsort(-s)[:k]]
print("answered right (of 51)      2 passages   4 passages")
for name, S in (("merged list", first), ("+ second look", look)): print(f"{name:26} " + "   ".join(f"{sum(right(answer(x[0], top(S[x[0]], k)), x[1]) for x in KNOWN):10}" for k in (2, 4)))
yes, no = (np.array([look[x[0]].max() for x in G]) for G in (KNOWN, NONE)); print(f"\nbest mark per question: with an answer in the handbook {np.median(yes):+.1f} (middle), without {np.median(no):+.1f}")
for t in (-8, -4, -2, 0, 2): print(f"  limit {t:+}: wrongly turned away {sum(yes < t):2} of {len(yes)}, rightly turned away {sum(no < t)} of {len(no)}")
print("the three lowest questions that do have an answer:"); [print(f"  {m:+.1f}  {q}") for m, q in sorted((look[x[0]].max(), x[0]) for x in KNOWN)[:3]]
