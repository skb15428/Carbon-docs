# Purpose: planner → workers → checker → writer, with a queue in front of each. It's too slow, so somebody doubles the workers. Nothing happens. Where's the jam, how do you see it, and what if the fast ones simply go on producing?
import heapq, random
def line(staff, secs=(4, 60, 25, 8), n=400, every=6., limit=None, seed=0):          # staff: how many at each of the four stations; every: a new order every 6 s; limit: at most so many in a queue, otherwise the one before has to wait
    r = random.Random(seed); Q = [[] for _ in staff]; free = list(staff); E = [(i * every * r.uniform(.6, 1.4), 0, i) for i in range(n)]; heapq.heapify(E); born, out, t, held, peak, area, last = {}, [], 0., [[] for _ in staff], [0] * 4, [0.] * 4, 0.
    def push(s, i, t): Q[s].append(i); peak[s] = max(peak[s], len(Q[s]))
    def start(t):
        for s in range(3, -1, -1):
            while Q[s] and free[s] and not (limit and s < 3 and len(Q[s + 1]) >= limit): i = Q[s].pop(0); free[s] -= 1; heapq.heappush(E, (t + secs[s] * r.lognormvariate(-.08, .4), s + 1, i))
    busy = [0.] * 4
    while E:
        t2, s, i = heapq.heappop(E); [busy.__setitem__(k, busy[k] + (staff[k] - free[k]) * (t2 - t)) for k in range(4)]; t = t2
        if s == 0: born[i] = t; push(0, i, t)
        else:
            free[s - 1] += 1
            if s < 4: push(s, i, t)
            else: out.append(t - born[i])
        start(t)
    out.sort(); return t / 60, out[len(out) // 2] / 60, [b / (staff[k] * t) for k, b in enumerate(busy)], peak
if __name__ == "__main__":
    print("400 orders, a new one every 6 s; planner 4 s, worker 60 s, checker 25 s, writer 8 s\n\nstaff                 | all finished after | half take | busy: planner, workers, checker, writer | longest queue in front of each")
    for n, s, l in (("1 · 10 · 1 · 2", (1, 10, 1, 2), None), ("1 · 20 · 1 · 2 (more workers)", (1, 20, 1, 2), None), ("1 · 11 · 5 · 2 (more checkers)", (1, 11, 5, 2), None), ("1 · 11 · 5 · 2, queues of at most 6", (1, 11, 5, 2), 6), ("1 · 10 · 1 · 2, queues of at most 6", (1, 10, 1, 2), 6)): a, b, u, p = line(s, limit=l); print(f"{n:36}| {a:4.0f} min | {b:5.1f} min | " + " ".join(f"{x:4.0%}" for x in u) + " | " + " · ".join(map(str, p)))
    print("\nneeded at each station = arrivals per second × seconds:", ", ".join(f"{n} {s / 6:.1f}" for n, s in (("planner", 4), ("workers", 60), ("checker", 25), ("writer", 8))))
