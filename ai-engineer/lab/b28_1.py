# Purpose: hash maps, two pointers and sliding windows on three shop questions: two orders that add up to a gift card, the best 7 days of sales, and the longest stretch of a basket with no repeated product. Each fast version is checked against brute force on random inputs, then both are timed as the input grows.
import random, time
def two_sum_brute(a, t):
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            if a[i] + a[j] == t: return (i, j)
    return None
def two_sum(a, t):                                                             # one pass: have I already seen the number I need?
    seen = {}
    for j, x in enumerate(a):
        if t - x in seen: return (seen[t - x], j)
        seen.setdefault(x, j)
    return None
def pair_sorted(a, t):                                                         # two pointers on sorted prices: move the end that is wrong
    i, j = 0, len(a) - 1
    while i < j:
        s = a[i] + a[j]
        if s == t: return (i, j)
        if s < t: i += 1
        else: j -= 1
    return None
def best_window_brute(a, k): return max(sum(a[i:i + k]) for i in range(len(a) - k + 1))
def best_window(a, k):                                                         # slide: add the day coming in, take away the day going out
    s = best = sum(a[:k])
    for i in range(k, len(a)): s += a[i] - a[i - k]; best = max(best, s)
    return best
def longest_unique_brute(a): return max((j - i for i in range(len(a) + 1) for j in range(i, len(a) + 1) if len(set(a[i:j])) == j - i), default=0)
def longest_unique(a):                                                         # grow on the right; when a product repeats, jump the left past its last place
    last, left, best = {}, 0, 0
    for right, x in enumerate(a):
        if last.get(x, -1) >= left: left = last[x] + 1
        last[x] = right; best = max(best, right - left + 1)
    return best

rng = random.Random(0); wrong = {"two sum": 0, "two pointers": 0, "best 7 days": 0, "longest unique": 0}
for _ in range(2_000):
    a = [rng.randrange(1, 60) for _ in range(rng.randrange(0, 30))]; t = rng.randrange(2, 100)
    b, f = two_sum_brute(a, t), two_sum(a, t); wrong["two sum"] += (b is None) != (f is None) or (f is not None and a[f[0]] + a[f[1]] != t)
    s = sorted(a); p = pair_sorted(s, t); wrong["two pointers"] += (p is None) != (b is None) or (p is not None and s[p[0]] + s[p[1]] != t)
    if len(a) >= 7: wrong["best 7 days"] += best_window(a, 7) != best_window_brute(a, 7)
    c = [rng.randrange(8) for _ in range(rng.randrange(0, 25))]; wrong["longest unique"] += longest_unique(c) != longest_unique_brute(c)
print("2,000 random inputs each, answers different from brute force: " + ", ".join(f"{k} {v}" for k, v in wrong.items()))

def timed(f, *args, reps=1):
    t0 = time.perf_counter()
    for _ in range(reps): f(*args)
    return (time.perf_counter() - t0) / reps
print(f"\n{'n':>7} {'two sum brute':>14} {'hash map':>9} {'window of 700, brute':>21} {'sliding':>8}")
for n in (1_000, 2_000, 4_000):
    a = [rng.randrange(10**9) for _ in range(n)]                               # no pair adds up: the worst case
    print(f"{n:7,} {timed(two_sum_brute, a, -1) * 1e3:11.0f} ms {timed(two_sum, a, -1, reps=20) * 1e3:6.2f} ms {timed(best_window_brute, a, 700, reps=3) * 1e3:18.1f} ms {timed(best_window, a, 700, reps=20) * 1e3:5.2f} ms")
print("doubling n: two-sum brute force about 4× slower each time (n²), the window brute force grows with n × k, the patterns about 2× (n)")
