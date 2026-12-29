# Purpose: the new index is bad. Going back takes a second if the old one still exists and the app only knows a nickname; hours if you've overwritten it. Played through with 101 real passages, one bad index (cut in the wrong places) and an exam of 55 questions.
import time, numpy as np
from lab import embed
from rag_first import P, V; from shop import DOCS, Q
KNOWN = [x for x in Q if x[2]]; QV = embed([x[0] for x in KNOWN], kind="query")
class Shelf:          # several indexes side by side; the app only knows the name “live”
    def __init__(s): s.idx, s.name, s.log = {}, {}, []
    def put(s, n, vec, ids): s.idx[n] = (vec, ids)
    def point(s, n, why): s.log.append((s.name.get("live"), n, why)); s.name["live"] = n
    def exam(s, n=None): v, ids = s.idx[n or s.name["live"]]; return sum(any(ids[i] in x[2] for i in np.argsort(-(v @ q))[:4]) for x, q in zip(KNOWN, QV)) / len(KNOWN)
if __name__ == "__main__":
    S = Shelf(); S.put("docs-20", V, [p[0] for p in P]); S.point("docs-20", "start"); T, I = [], []
    for k, _, h, t in P: w = t.split(); [(T.append(" ".join(w[i:i + 6])), I.append(k)) for i in range(0, len(w), 6)]          # the mistake: pieces of 6 words, without a title
    S.put("docs-27", embed(T), I); print(f"exam BEFORE switching over: docs-20 {S.exam('docs-20'):.0%}, docs-27 {S.exam('docs-27'):.0%} → {'switch over' if S.exam('docs-27') >= S.exam('docs-20') - .02 else 'don’t switch over'}"); S.point("docs-27", "somebody was in a hurry"); print(f"switched over all the same: live {S.exam():.0%}"); t = time.perf_counter(); S.point("docs-20", "exam worse"); print(f"back: live {S.exam():.0%}, switching took {(time.perf_counter() - t) * 1000:.0f} ms (with the exam); log: {S.log[1:]}"); n = 2_000_000; print(f"without the old index: re-calculate {n:,} passages = {n / 1500 / 60:.0f} minutes, plus filling the index {n / 8000 / 60:.0f}, and only then is it right again")
