# Purpose: an update of all 8 servers while 38 people per second keep asking. Four ways to do it: how many answers are broken off, how many people get theirs in time, how long does it take? And why does a balancer that counts connections not see any of it?
import numpy as np
from fleet import fleet, report, work
least = lambda S, r, t: min(S, key=lambda s: s.work_left())
def rollout(at_once, drain, extra, start=45., rate=38., sec=600, seed=0):
    lost, log, todo = [], dict(done=0, end=0.), list(range(8)); spare = []
    def tick(F, t):          # looks every second: who's finished starting, who may go next?
        for s in F:
            if getattr(s, "back", None) is not None and t >= s.back: s.back, s.ready = None, True; log["done"] += 1; log["end"] = t
            if getattr(s, "leaving", None) is not None and (not s.A and not s.W or t - s.leaving > drain): lost.extend(r for r in s.A + s.W); s.A, s.W, s.leaving, s.back = [], [], None, t + start
        away = sum(not s.ready for s in F[:8]); free = at_once - away
        if extra and not F[8].ready: free = 0          # first wait for the additional one
        for _ in range(max(0, free)):
            if todo: s = F[todo.pop(0)]; s.ready, s.leaving = False, t
        if extra and t >= start + 20: F[8].ready = log["done"] < 8
    X = work(rate, sec, seed, 800, 200, .6)
    F = fleet(X, 9 if extra else 8, least, events=[(t, lambda F, t=t: tick(F, t)) for t in np.arange(20., sec, 1.)] + ([(0., lambda F: setattr(F[8], "ready", False))] if extra else [])); q = report([r for r in X if 20 < r.t < 20 + 500], 500); return len(lost), q["ok"], q["ttft95"], (log["end"] - 20) / 60
if __name__ == "__main__":
    print("8 servers, 38 questions per second, a new version needs 45 s to start\nhow the update goes                       | broken off | in time | first token, slowest 5% | takes")
    for n, k in (("4 at a time, switched off at once", (4, 0., False)), ("1 at a time, switched off at once", (1, 0., False)), ("1 at a time, may finish first", (1, 300., False)), ("1 more first, then one by one, finish", (1, 300., True)), ("the same, 2 at a time", (2, 300., True))): a = rollout(*k); print(f"{n:41} | {a[0]:10} | {a[1]:7.0%} | {a[2]:21.2f} s | {a[3]:.1f} min")
    r = np.random.default_rng(3); load = r.lognormal(0, .7, 12); C = np.zeros(8)
    for i, l in enumerate(load): C[i % 8] += l          # twelve programs, each with one connection that stays open
    print(f"\ntwelve programs, each keeps one connection open. The balancer distributes connections: {[2] * 4 + [1] * 4} per server, looks fair\nquestions per server, in % of the average: {[int(x) for x in C / C.mean() * 100]}")
