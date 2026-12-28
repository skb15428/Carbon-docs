# Purpose: 20 customers share 8 servers. One of them suddenly sends 3,000 questions at once. What do the other 19 notice? Four ways to deal with it. And: a customer whose questions make servers crash.
import numpy as np
from itertools import combinations
from fleet import Req, fleet, report
least = lambda S, r, t: min(S, key=lambda s: s.work_left())
def traffic(sec=300, seed=0): r = np.random.default_rng(seed); X = [Req(t, int(r.lognormal(6.4, .5)), int(r.lognormal(5.2, .5)), tag=int(c)) for t, c in zip(r.uniform(0, sec, 12 * sec), r.integers(1, 20, 12 * sec))]; return X + [Req(60 + i * 1e-4, int(r.lognormal(6.4, .5)), int(r.lognormal(5.2, .5)), tag=0) for i in range(3000)]
PAIR = list(combinations(range(8), 2)); HOME = {c: PAIR[(c * 11 + 3) % 28] for c in range(20)}
def play(way):
    X = traffic(); now = {}; k = dict(batch=45)
    if way == "fair": k["order"] = lambda r: (now.get(r.tag, 0), r.t)
    def count(F): now.clear(); [now.__setitem__(r.tag, now.get(r.tag, 0) + 1) for s in F for r in s.A]
    hold = [r for r in X if r.tag == 0] if way == "limit" else []; Y = [r for r in X if not (way == "limit" and r.tag == 0)]
    def let_in(F):          # at most 60 of one customer at the same time, the rest waits at the door
        n = sum(r.tag == 0 for s in F for r in s.A + s.W)
        while hold and n < 60: r = hold.pop(0); s = min(F, key=lambda s: s.work_left()); r.left = r.inp; s.add(r); n += 1
    ch = (lambda S, r, t: least([S[i] for i in HOME[r.tag]], r, t)) if way == "shard" else least; ev = [(t, count) for t in np.arange(60, 300, .1)] if way == "fair" else [(t, let_in) for t in np.arange(60, 700, .1)] if way == "limit" else None
    fleet(Y, 8, ch, tail=600, events=ev, **k); S = [r for r in X if r.tag and r.t > 60]; q = report(S, 240); B = [r.end for r in X if r.tag == 0 and r.end]; hit = [c for c in range(1, 20) if (lambda L: L and np.mean([(r.first or 1e9) - r.t > 2 for r in L]) > .05)([r for r in S if r.tag == c])]; return q["ttft95"], q["ok"], len(hit), (max(B) - 60 if len(B) == 3000 else None)
if __name__ == "__main__":
    print("way                                    | the other 19: first token, slowest 5% | in time | customers who notice | the big one's done after")
    for n, w in (("first come, first served", "fifo"), ("fair: whoever has fewest running", "fair"), ("at most 60 per customer at once", "limit"), ("each customer only on 2 of the 8", "shard")): a = play(w); print(f"{n:38} | {a[0]:35.1f} s | {a[1]:7.0%} | {a[2]:20} | {f'{a[3]:.0f} s' if a[3] else 'not in 14 minutes'}")
    both = [len(set(HOME[0]) & set(HOME[c])) for c in range(1, 20)]; print(f"\na customer whose questions make servers crash:\n  everybody everywhere: 8 of 8 servers down, 19 of 19 others hit\n  2 of 8 each:          2 servers down; {both.count(2)} of 19 lose both, {both.count(1)} lose one of their two, {both.count(0)} notice nothing")
