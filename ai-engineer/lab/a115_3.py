# Purpose: send the question where its beginning is already known. 8 servers, 400 documents of 8,000 tokens, some asked about often; each server can remember 12 of them. Five ways, and what happens when a ninth server joins?
import numpy as np, hashlib
from collections import OrderedDict
from fleet import Req, fleet, in_turn, report
DOC = 8000
class Memory:          # what does a server remember? The last 12 documents
    def __init__(s): s.d = {}
    def of(s, S): return s.d.setdefault(S.name, OrderedDict())
    def knows(s, S, doc): return doc in s.of(S)
    def use(s, S, r):
        m = s.of(S); r.cached = DOC if r.tag in m else 0; r.left = r.inp - r.cached; m[r.tag] = 1; m.move_to_end(r.tag); len(m) > 12 and m.popitem(last=False)
H = lambda x: int(hashlib.md5(str(x).encode()).hexdigest()[:8], 16)
def ring(names, points=100): return sorted((H((n, p)), n) for n in names for p in range(points))          # consistent hashing: servers have many places on a circle, a document belongs to the next one
def owner(R, doc): h = H(doc); return next((n for p, n in R if p >= h), R[0][1])
def traffic(rate, sec, seed=0): r = np.random.default_rng(seed); p = 1 / np.arange(1, 401) ** .9; T = np.sort(r.uniform(0, sec, int(rate * sec))); return [Req(t, DOC + int(r.lognormal(5, .5)), int(r.lognormal(5.2, .5)), tag=int(d)) for t, d in zip(T, r.choice(400, len(T), p=p / p.sum()))]
def ways():
    M = Memory(); R = ring(range(8)); turn = in_turn()
    def wrap(f):
        def g(S, r, t): s = f(S, r, t); M.use(s, r); return s
        return g
    def bounded(S, r, t):          # the owner, unless he has clearly more to do than the average: then the next one on the circle
        w = {s.name: s.work_left() for s in S}; lim = 1.25 * (np.mean(list(w.values())) + 4000); i = owner(R, r.tag); return next(S[(i + k) % 8] for k in range(9) if w[(i + k) % 8] <= lim or k == 8)
    return {"in turn": wrap(turn), "least work": wrap(lambda S, r, t: min(S, key=lambda s: s.work_left())), "always the same (fingerprint)": wrap(lambda S, r, t: S[H(r.tag) % 8]), "the same, unless too full": wrap(bounded), "work + what has to be read": wrap(lambda S, r, t: min(S, key=lambda s: s.work_left() + (0 if M.knows(s, r.tag) else DOC)))}
if __name__ == "__main__":
    print("8 servers, 10 questions per second about 400 documents\nhow it's distributed           | from the cache | first token: middle | slowest 5% | in time | busiest server")
    for n, w in ways().items():
        X = traffic(10, 300); F = fleet(X, 8, w); q = report(X, 300); c = [len(s.all) for s in F]; print(f"{n:30} | {sum(r.cached for r in X) / sum(r.inp for r in X):14.0%} | {q['ttft'] * 1000:16.0f} ms | {q['ttft95']:8.2f} s | {q['ok']:7.0%} | {max(c) / np.mean(c):.2f} × the average")
    A, B = ring(range(8)), ring(range(9)); print(f"\na ninth server joins: how many documents get a new home?\n  number % servers       {np.mean([H(d) % 8 != H(d) % 9 for d in range(4000)]):.0%}\n  places on a circle     {np.mean([owner(A, d) != owner(B, d) for d in range(4000)]):.0%}")
