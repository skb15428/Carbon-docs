# Purpose: free and paying people share the same cards. At the peak more comes than fits. Who waits how long? Four rules, on two evenings: a normal one with many free users, and one on which a paying company starts a mass job.
import heapq, random
from collections import deque
def run(rule, evening, seconds=1500, places=100, hold=10.):
    r = random.Random(3); arr, busy, q, out, t = [], [], {k: deque() for k in ("pay", "job", "free")}, {k: [] for k in ("pay", "job", "free")}, 0.
    while t < seconds:
        rush = 400 < t < 700; rate = dict(pay=1.4, free=10.3 if rush and evening == "many free ones" else 6.5, job=9. if rush and evening == "mass job" else 0.); s = sum(rate.values()); t += r.expovariate(s); arr.append((t, r.choices(list(rate), rate.values())[0], r.expovariate(1 / hold)))
    i, now, jobs = 0, 0., 0
    while i < len(arr) or any(q.values()):
        while busy and busy[0][0] <= now: jobs -= heapq.heappop(busy)[1] == "job"
        while i < len(arr) and arr[i][0] <= now: q[arr[i][1]].append(arr[i]); i += 1
        while len(busy) < places:
            can = [k for k in q if q[k] and not (k == "job" and "limit" in rule and jobs >= 15)]
            if not can: break
            k = min(can, key=lambda k: q[k][0][0]) if rule == "first come, first served" else min(can, key=lambda k: ("pay job free" if "limit" not in rule else "pay free job").index(k))
            a = q[k].popleft(); out[k].append(now - a[0]); jobs += k == "job"; heapq.heappush(busy, (now + a[2], k))
        now = min([x for x in (busy[0][0] if busy else None, arr[i][0] if i < len(arr) else None) if x is not None and x > now], default=now + 1)
    q95 = lambda xs: sorted(xs)[int(.95 * len(xs))] if xs else 0; return [q95(out[k]) for k in ("pay", "free", "job")]
if __name__ == "__main__":
    print("waiting for the first word, p95 (s) | many free ones: paying, free | mass job: other paying ones, free, the job itself")
    for n in ("first come, first served", "paying first", "paying first, limit per customer"): a, b = run(n, "many free ones"), run(n, "mass job"); print(f"{n:35} | {a[0]:15.0f}, {a[1]:4.0f}        | {b[0]:18.0f}, {b[1]:4.0f}, {b[2]:5.0f}")
    print("\n“paying first” helps on the normal evening. Against one customer who takes everything only a limit per customer helps: his job waits in its own queue (or runs at night for half the price)")
