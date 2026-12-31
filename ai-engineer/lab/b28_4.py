# Purpose: binary search: the first price at or above a budget (written by hand, checked against bisect on every small case), three common off-by-one versions caught by the same exhaustive test, and search on the answer: the smallest van capacity that delivers every parcel within the days allowed.
import bisect, itertools, random, time
def first_at_least(a, x):                                                     # the answer is always in [lo, hi]; the loop ends when they meet
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x: lo = mid + 1
        else: hi = mid
    return lo
def bug_hi_inclusive(a, x):                                                   # hi = len(a) - 1: can never answer “past the end”
    lo, hi = 0, len(a) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x: lo = mid + 1
        else: hi = mid
    return lo
def bug_lo_mid(a, x, cap=100):                                                # lo = mid: stuck forever when lo + 1 == hi
    lo, hi, n = 0, len(a), 0
    while lo < hi:
        n += 1
        if n > cap: return "never ends"
        mid = (lo + hi) // 2
        if a[mid] < x: lo = mid
        else: hi = mid
    return lo
def bug_le(a, x):                                                             # <= instead of <: finds the first value above x, not at least x
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] <= x: lo = mid + 1
        else: hi = mid
    return lo
cases = [(list(a), x) for n in range(7) for a in itertools.combinations_with_replacement(range(4), n) for x in range(-1, 5)]
for name, f in (("by hand", first_at_least), ("hi = len − 1", bug_hi_inclusive), ("lo = mid", bug_lo_mid), ("<= for <", bug_le)):
    bad = [(a, x) for a, x in cases if f(a, x) != bisect.bisect_left(a, x)]
    print(f"{name:13} wrong on {len(bad):4} of {len(cases):,} small cases" + (f", e.g. a={bad[0][0]}, x={bad[0][1]} → {f(*bad[0])} (should be {bisect.bisect_left(*bad[0])})" if bad else ""))

def days_needed(parcels, cap):                                                # load parcels in order until the next won’t fit, then a new day
    days, load = 1, 0
    for p in parcels:
        if load + p > cap: days += 1; load = 0
        load += p
    return days
def smallest_capacity(parcels, d):                                            # days_needed only falls as capacity rises: binary search on the answer
    lo, hi, checks = max(parcels), sum(parcels), 0
    while lo < hi:
        mid = (lo + hi) // 2; checks += 1
        if days_needed(parcels, mid) <= d: hi = mid
        else: lo = mid + 1
    return lo, checks
def smallest_capacity_brute(parcels, d):
    for cap in range(max(parcels), sum(parcels) + 1):
        if days_needed(parcels, cap) <= d: return cap, cap - max(parcels) + 1
rng = random.Random(0); wrong = 0
for _ in range(300):
    p = [rng.randrange(1, 50) for _ in range(rng.randrange(1, 25))]; d = rng.randrange(1, len(p) + 1); wrong += smallest_capacity(p, d)[0] != smallest_capacity_brute(p, d)[0]
print(f"\nvan capacity: binary search and trying every capacity disagree on {wrong} of 300 random cases")
p = [rng.randrange(20, 400) for _ in range(5_000)]
for name, f in (("binary search", smallest_capacity), ("try every capacity", smallest_capacity_brute)):
    t0 = time.perf_counter(); cap, checks = f(p, 60); print(f"  5,000 parcels in 60 days, {name:18}: {cap:,} kg after {checks:,} checks, {(time.perf_counter() - t0) * 1e3:,.0f} ms")
a = sorted(rng.randrange(10**9) for _ in range(1_000_000)); xs = [rng.randrange(10**9) for _ in range(200)]
t0 = time.perf_counter(); [bisect.bisect_left(a, x) for x in xs]; t_b = time.perf_counter() - t0
t0 = time.perf_counter(); [x in a for x in xs[:20]]
print(f"\n1,000,000 sorted prices: binary search {t_b / 200 * 1e6:.1f} µs a lookup (20 halvings), `x in list` {(time.perf_counter() - t0) / 20 * 1e3:.1f} ms a lookup")
