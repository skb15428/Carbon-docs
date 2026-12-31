# Purpose: dynamic programming basics: count the calls a plain recursion makes against a memo, coin change where the greedy answer is wrong for odd coupon values, packing a van for the most value (0/1 knapsack against trying every subset), and the longest common subsequence of two product descriptions. Each DP checked against brute force.
import functools, itertools, random, time
calls = {"plain": 0, "memo": 0}
def ways_plain(n):                                                            # ways to climb n stairs taking 1 or 2 at a time
    calls["plain"] += 1; return 1 if n <= 1 else ways_plain(n - 1) + ways_plain(n - 2)
@functools.cache
def ways_memo(n): calls["memo"] += 1; return 1 if n <= 1 else ways_memo(n - 1) + ways_memo(n - 2)
w_plain, w_memo = ways_plain(30), ways_memo(30)
print(f"ways to climb 30 stairs: {w_plain:,} (memo: {w_memo:,}); plain recursion made {calls['plain']:,} calls, with a memo {calls['memo']} calls")

def coins_dp(coins, amount):                                                  # best[a] = fewest coins for amount a, built from smaller amounts
    best = [0] + [float("inf")] * amount
    for a in range(1, amount + 1):
        best[a] = min((best[a - c] + 1 for c in coins if c <= a), default=float("inf"))
    return best[amount]
def coins_greedy(coins, amount):
    n = 0
    for c in sorted(coins, reverse=True): n += amount // c; amount %= c
    return n if amount == 0 else float("inf")
for coins in ([1, 2, 5, 10, 20, 50, 100], [1, 3, 4], [1, 15, 25]):
    worse = [a for a in range(1, 301) if coins_greedy(coins, a) > coins_dp(coins, a)]
    print(f"coins {str(coins):26} greedy uses more coins than needed for {len(worse):3} of 300 amounts" + (f", e.g. {worse[0]}: greedy {coins_greedy(coins, worse[0])}, best {coins_dp(coins, worse[0])}" if worse else ""))

def van_dp(items, cap):                                                       # best[w] = most value within weight w, each item used at most once
    best = [0] * (cap + 1)
    for w, v in items:
        for c in range(cap, w - 1, -1): best[c] = max(best[c], best[c - w] + v)   # go downwards so an item isn’t used twice
    return best[cap]
def van_brute(items, cap):
    return max(sum(v for _, v in s) for r in range(len(items) + 1) for s in itertools.combinations(items, r) if sum(w for w, _ in s) <= cap)
rng = random.Random(0); wrong = 0
for _ in range(300):
    it = [(rng.randrange(1, 30), rng.randrange(1, 100)) for _ in range(rng.randrange(0, 10))]; wrong += van_dp(it, 50) != van_brute(it, 50)
print(f"\nvan of 50 kg: DP and every subset disagree on {wrong} of 300 random loads")
for n in (12, 16, 20):
    it = [(rng.randrange(5, 40), rng.randrange(100, 5000)) for _ in range(n)]
    t0 = time.perf_counter(); v1 = van_dp(it, 120); t_dp = time.perf_counter() - t0; t0 = time.perf_counter(); v2 = van_brute(it, 120)
    print(f"  {n} items: DP {t_dp * 1e3:.2f} ms, every subset ({2 ** n:,}) {(time.perf_counter() - t0) * 1e3:,.0f} ms, same best value: {v1 == v2}")

def lcs(a, b):                                                                # table: longest common subsequence of a[:i] and b[:j]
    t = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1): t[i][j] = t[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] else max(t[i - 1][j], t[i][j - 1])
    out, i, j = [], len(a), len(b)                                            # walk back through the table to recover the words
    while i and j:
        if a[i - 1] == b[j - 1]: out.append(a[i - 1]); i -= 1; j -= 1
        elif t[i - 1][j] >= t[i][j - 1]: i -= 1
        else: j -= 1
    return out[::-1]
def lcs_brute(a, b): return max((r for r in range(len(a) + 1) for s in itertools.combinations(a, r) if (it := iter(b)) and all(x in it for x in s)), default=0)
wrong = sum(len(lcs(a, b)) != lcs_brute(a, b) for a, b in (([rng.choice("abc") for _ in range(rng.randrange(8))], [rng.choice("abc") for _ in range(rng.randrange(8))]) for _ in range(300)))
old, new = "solid teak 3 seater sofa with grey cushions".split(), "solid sheesham 3 seater sofa with blue cushions and pillows".split()
print(f"\nlongest common subsequence: wrong on {wrong} of 300 random pairs; two descriptions share {' '.join(lcs(old, new))!r}")
