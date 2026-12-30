# Purpose: step 3: retries, simulated millisecond by millisecond: 300 clients, a service that is down for 2 seconds and afterwards takes 40 requests per 100 ms. Try again at once, every second, with doubling waits, or with doubling waits and jitter. (A simulation: an HTTP server in Python would be the bottleneck itself.)
import heapq, random
def simulate(way, n=300, down=2000, cap=40, tries=15, seed=0):
    r = random.Random(seed); q = [(0, i, 0) for i in range(n)]; heapq.heapify(q); used = {}; total = 0; done = {}; gave_up = 0
    while q:
        t, i, k = heapq.heappop(q); total += 1; w = t // 100
        if t >= down and used.get(w, 0) < cap: used[w] = used.get(w, 0) + 1; done[i] = t; continue          # served
        if k + 1 == tries: gave_up += 1; continue
        base = 100 * 2 ** k; wait = {"at once": 1, "every second": 1000, "every second ± jitter": r.uniform(0, 1000), "doubling": base, "doubling + jitter": r.uniform(0, base), "doubling + jitter, ≤ 1 s": r.uniform(0, min(base, 1000))}[way]; heapq.heappush(q, (t + max(1, int(min(wait, 10_000))), i, k + 1))
    busy = {}; return total, max(done.values()) / 1000 if done else None, gave_up
if __name__ == "__main__":
    print(f"average of 20 runs\n{'':26}{'requests sent':>14}{'last one served':>17}{'gave up after 15':>18}")
    for way in ("at once", "every second", "every second ± jitter", "doubling", "doubling + jitter", "doubling + jitter, ≤ 1 s"):
        runs = [simulate(way, seed=s) for s in range(20)]; t = sum(x[0] for x in runs) / 20; g = sum(x[2] for x in runs) / 20; last = None if any(x[1] is None for x in runs) else sum(x[1] for x in runs) / 20; print(f"{way:26}{t:14,.0f}" + (f"{last:15.1f} s" if last else f"{'nobody':>17}") + f"{g:18.0f}")
    print("\n(the service could have answered all 300 in 0.8 s after it came back, at 2.8 s)")
