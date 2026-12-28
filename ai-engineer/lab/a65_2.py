# Purpose: does the source behind the answer really belong to it? The model names its source itself ([2]), compared with a program that looks for the best matching passage afterwards.
import re, numpy as np
from lab import ask, embed, rerank
from rag import KNOWN, P, SYSTEM, TEXTS, answer, right, search, sources
def with_marks(q, H): return ask(f"Question: {q}\n\nSources:\n{sources(H)}\n\nQuestion: {q}\nAnswer in one short sentence with the exact numbers from the sources. End the sentence with the number of the source you used in square brackets, like [2].", SYSTEM, max_tokens=80)
index = {p[0]: i for i, p in enumerate(P)}; own = after = none = n = n2 = 0; said = []
for q, pat, src, _ in KNOWN:
    H = search(q); a = with_marks(q, H); m = [int(x) for x in re.findall(r"\[(\d)\]", a)]
    if right(a, pat): n += 1; none += not m; own += any(1 <= k <= len(H) and H[k - 1][0] in src for k in m); said += m[:1]
    b = answer(q, H)
    if right(b, pat): n2 += 1; s = rerank(f"{q} {b}", [TEXTS[index[h[0]]] for h in H]); after += H[int(np.argmax(s))][0] in src
print(f"asked for [n]:            {n} of 51 answers right; named the right source {own}, a wrong one {n - own - none}, none {none}"); print("numbers it named:        ", {k: said.count(k) for k in sorted(set(said))})
print(f"source assigned afterwards: {n2} of 51 answers right; right source {after} of {n2}")
q = "What does shipping to Ladakh cost?"; H = search(q); print(f"\n{q}\n  {with_marks(q, H)}\n  sources: {[h[0] for h in H]}")
