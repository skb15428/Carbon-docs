# Purpose: where do pairs come from? From the log (what was clicked) and from a language model that writes questions for each passage. Both are dirty: we check them before training on them.
import numpy as np
from collections import Counter
from lab import ask, rerank
from finder import IDS, NORMAL, PASS, TEXT, desk
def clicks(seed=0, n=600):          # the service desk's log: usually the right one is clicked, sometimes simply the first, sometimes by mistake
    r = np.random.default_rng(seed); D = desk(0); out = []
    for _ in range(n): q, p = D[r.integers(len(D))]; u = r.random(); out.append((q, p if u < .72 else IDS[r.integers(len(IDS))] if u < .85 else IDS[0]))
    return out
def from_log(L, least=3, share=.6):          # only pairs that several people clicked and that clearly lead
    C = {}; [C.setdefault(q, Counter()).update([p]) for q, p in L]; return [(q, c.most_common(1)[0][0]) for q, c in C.items() if c.most_common(1)[0][1] >= least and c.most_common(1)[0][1] / sum(c.values()) >= share]
def written(k=2):          # questions written by the language model, two per passage
    out = []
    for i, t in enumerate(TEXT):
        for s in range(k): q = ask(f"Text:\n{t}\n\nWrite one short question from a customer that this text answers. {'Use other words than the text.' if s else ''} Answer only with the question.", max_tokens=40, temperature=.7, seed=s).strip().strip('"').split("\n")[0]; out.append((q, IDS[i]))
    return out
def usable(P, top=3):          # round trip: does the reranker find the passage again with this question, among 12 candidates?
    from finder import Enc; m = Enc(); V = m.vec(TEXT); R = (m.vec(["Represent this sentence for searching relevant passages: " + q for q, _ in P]) @ V.T).argsort(1, descending=True)[:, :12].tolist(); at = {p: i for i, p in enumerate(IDS)}; good = []
    for (q, p), c in zip(P, R): c = c if at[p] in c else c[:-1] + [at[p]]; s = rerank(q, [TEXT[i] for i in c]); good.append(sorted(range(12), key=lambda j: -s[j]).index(c.index(at[p])) < top)
    return [x for x, g in zip(P, good) if g]
if __name__ == "__main__":
    L, truth = clicks(), dict(desk(0)); F = from_log(L); print(f"log: {len(L)} clicks, {sum(truth[q] == p for q, p in L) / len(L):.0%} on the right passage\nafter the filter (at least 3 clicks, 60% agree): {len(F)} questions, {sum(truth[q] == p for q, p in F) / len(F):.0%} right")
    W = written(); U = usable(W); print(f"\nwritten by the language model: {len(W)} questions, {len(U)} pass the round trip"); [print(f"   {p:32} ← {q}") for q, p in U[:4]]; print("   thrown out, for example:", next(f"{q}  (for {p})" for q, p in W if (q, p) not in U)); same = {q.lower() for q, _ in NORMAL}; print("identical with an exam question:", sum(q.lower() in same for q, _ in U))
