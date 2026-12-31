# Purpose: intervals and scheduling on delivery questions: merge overlapping delivery slots, the fewest vans so no slot waits (a heap of finish times), the most installations one team can do (earliest finish first, against three other greedy rules and brute force), and the free time two people share.
import heapq, itertools, random
def merge(slots):
    out = []
    for s, e in sorted(slots):
        if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)           # touches or overlaps the last one: extend it
        else: out.append([s, e])
    return [tuple(x) for x in out]
def covered(slots): return {t for s, e in slots for t in range(s, e)}          # brute force: every minute covered
def vans(slots):                                                              # min-heap of the times busy vans come free
    free = []
    for s, e in sorted(slots):
        if free and free[0] <= s: heapq.heapreplace(free, e)
        else: heapq.heappush(free, e)
    return len(free)
def vans_brute(slots): return max((sum(s <= t < e for s, e in slots) for t in range(0, 200)), default=0)
def most_jobs(jobs, key):                                                     # a greedy rule: take jobs in `key` order if they clash with none taken
    taken = []
    for s, e in sorted(jobs, key=key):
        if all(e <= ts or te <= s for ts, te in taken): taken.append((s, e))
    return len(taken)
def most_jobs_brute(jobs):
    for r in range(len(jobs), 0, -1):
        for c in itertools.combinations(sorted(jobs), r):
            if all(a[1] <= b[0] for a, b in zip(c, c[1:])): return r
    return 0
def shared_free(a, b):                                                        # two pointers over two sorted lists of free time
    i = j = 0; out = []
    while i < len(a) and j < len(b):
        s, e = max(a[i][0], b[j][0]), min(a[i][1], b[j][1])
        if s < e: out.append((s, e))
        if a[i][1] < b[j][1]: i += 1
        else: j += 1
    return out

rng = random.Random(0); wrong = {"merge": 0, "vans": 0}
rules = {"earliest finish": lambda j: j[1], "earliest start": lambda j: j[0], "shortest": lambda j: j[1] - j[0], "fewest clashes": None}
short = dict.fromkeys(rules, 0); trials = 400
for _ in range(trials):
    slots = [(s := rng.randrange(0, 150), s + rng.randrange(1, 40)) for _ in range(rng.randrange(0, 12))]
    wrong["merge"] += covered(merge(slots)) != covered(slots) or any(a[1] >= b[0] for a, b in zip(merge(slots), merge(slots)[1:]))
    wrong["vans"] += vans(slots) != vans_brute(slots)
    best = most_jobs_brute(slots)
    for name, key in rules.items():
        if key is None: key = lambda j, sl=slots: (sum(not (j[1] <= o[0] or o[1] <= j[0]) for o in sl), j[1])
        short[name] += most_jobs(slots, key) < best
print("400 random days of delivery slots, different from brute force: " + ", ".join(f"{k} {v}" for k, v in wrong.items()))
print("most installations by one team, days where a greedy rule falls short of the best:")
for name, n in short.items(): print(f"  {name:16} {n:3} of {trials}")
day = [(9 * 60, 10 * 60), (9 * 60 + 30, 11 * 60), (10 * 60 + 30, 12 * 60), (13 * 60, 14 * 60), (13 * 60 + 15, 13 * 60 + 45), (16 * 60, 17 * 60)]
hm = lambda m: f"{m // 60:02}:{m % 60:02}"
print(f"\nKaveri Home’s Tuesday: slots merged into {[(hm(s), hm(e)) for s, e in merge(day)]}; vans needed {vans(day)}")
asha, ravi = [(9 * 60, 10 * 60), (12 * 60, 15 * 60), (16 * 60, 18 * 60)], [(9 * 60 + 30, 13 * 60), (14 * 60 + 30, 16 * 60 + 30)]
print(f"Asha and Ravi are both free: {[(hm(s), hm(e)) for s, e in shared_free(asha, ravi)]}")
