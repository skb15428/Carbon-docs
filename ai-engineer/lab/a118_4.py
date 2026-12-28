# Purpose: more is wanted than there is. Refuse, let everybody wait, or let the right ones wait? A queue with three classes, a peak of ten minutes. Who gets his answer in good time, and how many answers are produced that nobody's waiting for any more?
import heapq, numpy as np
PATIENCE = dict(live=8., work=60., night=3600.)          # seconds until somebody gives up, or until it's worthless
def play(way, sec=1800, cap=10., seed=0):
    r = np.random.default_rng(seed); rate = lambda t: 8 if not 600 < t < 1200 else 16; J = []
    for t in np.sort(r.uniform(0, sec, 16 * sec)):
        if r.random() < rate(t) / 16: J.append((t, r.choice(["live", "work", "night"], p=[.5, .2, .3])))
    Q, i, t, good, waste, no, n, done, W = [], 0, 0., {k: 0 for k in PATIENCE}, 0, 0, {k: 0 for k in PATIENCE}, [], []; rank = dict(live=0, work=1, night=2)
    while i < len(J) or Q:
        while i < len(J) and J[i][0] <= t:
            a, c = J[i]; i += 1; n[c] += 1; key = {"fifo": a, "refuse": a, "class": (rank[c], a), "aging": a + dict(live=0, work=45, night=1200)[c], "deadline": a + dict(live=0, work=45, night=1200)[c]}[way]
            if way == "refuse" and len(Q) >= 40: no += 1; continue
            heapq.heappush(Q, (key, a, c))
        if not Q: t = J[i][0] if i < len(J) else t; continue
        _, a, c = heapq.heappop(Q)
        if way == "deadline" and t - a > PATIENCE[c]: continue          # nobody's waiting for it any more: don't even start
        t += 1 / cap
        if t - a <= PATIENCE[c]: good[c] += 1
        else: waste += 1
        c == "night" and W.append(t - a)
    return [good[k] / n[k] for k in PATIENCE], waste, max(W) / 60
if __name__ == "__main__":
    print("10 a second are possible, 8 come, for ten minutes 16\nrule                                   | in good time: live | work | night | produced for nobody | longest wait of a night job")
    for n, w in (("one queue, first come first served", "fifo"), ("full at 40: refuse at once", "refuse"), ("live first, then work, then night", "class"), ("by the latest useful time", "aging"), ("the same, drop what's too late", "deadline")): g, x, m = play(w); print(f"{n:38} | {g[0]:18.0%} | {g[1]:4.0%} | {g[2]:5.0%} | {x:19,} | {m:.0f} min")
