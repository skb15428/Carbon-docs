# Purpose: try again, but how? A service is gone for 30 seconds, then limited to 50 calls per second while it recovers. 300 workers want something from it. Compares four ways of repeating.
import heapq, random
def run(delay, tries=12, n=300, seed=0):
    r = random.Random(seed); q = [(r.random() * 2, i, 0) for i in range(n)]; heapq.heapify(q); used, done, calls, peak, per = {}, {}, 0, 0, {}
    while q:
        t, i, k = heapq.heappop(q); sec = int(t); calls += 1; per[sec] = per.get(sec, 0) + 1
        ok = t >= 30 and used.get(sec, 0) < 50
        if ok: used[sec] = used.get(sec, 0) + 1; done[i] = t; continue
        if k + 1 < tries: heapq.heappush(q, (t + delay(k, r), i, k + 1))
    return len(done), calls, max([c for s, c in per.items() if s >= 5], default=0), max(done.values()) if done else 0
W = {"at once, every 0.1 s": (lambda k, r: .1, 12), "every 5 s": (lambda k, r: 5, 12), "1, 2, 4, 8 … s": (lambda k, r: min(60, 2 ** k), 12), "1, 2, 4, 8 … s, with chance": (lambda k, r: r.random() * min(60, 2 ** k), 12)}
print(f"{'way':30} finished | calls | most in one second (after 5 s) | all finished after")
for n, (d, t) in W.items(): a, c, p, last = run(d, t); print(f"{n:30} {a:4} of 300 | {c:5} | {p:28} | {last:6.0f} s")
