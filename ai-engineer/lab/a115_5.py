# Purpose: chat and a pile of night work on the same servers. Four ways: all in one queue, separate servers, chat first, or chat first and the pile only fills the gaps. The chat has a wave: 4 → 14 → 4 questions per second.
import numpy as np
from fleet import Req, fleet, report
least = lambda S, r, t: min(S, key=lambda s: s.work_left())
def chat(sec=600, seed=0): r = np.random.default_rng(seed); T = np.sort(r.uniform(0, sec, 14 * sec)); T = T[r.uniform(0, 14, len(T)) < 4 + 10 * np.exp(-((T - 300) / 110) ** 2)]; return [Req(t, int(r.lognormal(6.6, .5)), int(r.lognormal(5.2, .5)), tag="chat") for t in T]
def pile(n=6000, seed=1): r = np.random.default_rng(seed); return [Req(0, int(r.lognormal(8, .3)), 150, tag="pile") for _ in range(n)]
def play(way, sec=600):
    X, P = chat(), pile(); rest = list(P); order = (lambda r: (r.tag != "chat", r.t)) if way in ("first", "gaps") else None
    def feed(F):          # every quarter of a second: hand out from the pile
        for s in F:
            if way == "apart" and s.name != 3: continue
            goal = 18 if way == "gaps" else 60; room = goal - s.count()
            for _ in range(max(0, room)):
                if rest: r = rest.pop(0); r.t = s.t; s.add(r)
    ch = (lambda S, r, t: least(S[:3], r, t)) if way == "apart" else least; F = fleet(X, 4, ch, tail=0, order=order, events=[(t, feed) for t in np.arange(0, sec, .25)]); q = report([r for r in X if r.t < sec - 30], sec); peak = report([r for r in X if 220 < r.t < 380], sec); return q["ttft95"], q["ok"], peak["ok"], sum(r.end is not None for r in P)
if __name__ == "__main__":
    print("4 servers, ten minutes\nway                              | chat: first token, slowest 5% | in time | in time at the peak | done from the pile")
    for n, w in (("all in one queue", "mixed"), ("separate: 3 for chat, 1 for the pile", "apart"), ("chat first", "first"), ("chat first, the pile fills the gaps", "gaps")): a = play(w); print(f"{n:37} | {a[0]:21.2f} s | {a[1]:7.0%} | {a[2]:19.0%} | {a[3]:,}")
