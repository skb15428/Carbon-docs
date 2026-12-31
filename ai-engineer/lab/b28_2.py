# Purpose: stacks, queues and heaps on shop questions: are a formula’s brackets balanced, how many days until a product’s price rises, the highest price in every 7-day window, the 10 best sellers, and the median order value as orders stream in. Checked against brute force; then the cost of the wrong container measured.
import bisect, heapq, random, statistics, time
from collections import deque
def balanced(s):                                                               # a stack: the last bracket opened must close first
    pair, st = {")": "(", "]": "[", "}": "{"}, []
    for ch in s:
        if ch in "([{": st.append(ch)
        elif ch in pair and (not st or st.pop() != pair[ch]): return False
    return not st
def days_until_higher(p):                                                      # monotonic stack of days still waiting for a higher price
    out, st = [0] * len(p), []
    for i, x in enumerate(p):
        while st and p[st[-1]] < x: j = st.pop(); out[j] = i - j
        st.append(i)
    return out
def days_until_higher_brute(p): return [next((j - i for j in range(i + 1, len(p)) if p[j] > p[i]), 0) for i in range(len(p))]
def window_max(a, k):                                                          # a deque of days that could still be a window’s maximum
    q, out = deque(), []
    for i, x in enumerate(a):
        while q and a[q[-1]] <= x: q.pop()
        q.append(i)
        if q[0] <= i - k: q.popleft()
        if i >= k - 1: out.append(a[q[0]])
    return out
class RunningMedian:                                                           # lower half in a max-heap, upper half in a min-heap
    def __init__(self): self.lo, self.hi = [], []
    def add(self, x):
        heapq.heappush(self.lo, -x); heapq.heappush(self.hi, -heapq.heappop(self.lo))
        if len(self.hi) > len(self.lo): heapq.heappush(self.lo, -heapq.heappop(self.hi))
    def median(self): return -self.lo[0] if len(self.lo) > len(self.hi) else (-self.lo[0] + self.hi[0]) / 2

rng = random.Random(0); wrong = dict.fromkeys(["brackets", "days until higher", "window max", "top 10", "running median"], 0)
for _ in range(2_000):
    s = "".join(rng.choice("()[]{}A1+") for _ in range(rng.randrange(0, 12)))
    ref = "".join(c for c in s if c in "()[]{}")                               # brute force: keep the brackets, delete innermost pairs until none change
    while any(p in ref for p in ("()", "[]", "{}")): ref = ref.replace("()", "").replace("[]", "").replace("{}", "")
    wrong["brackets"] += balanced(s) != (not any(c in ref for c in "()[]{}"))
    p = [rng.randrange(1, 20) for _ in range(rng.randrange(0, 30))]; wrong["days until higher"] += days_until_higher(p) != days_until_higher_brute(p)
    if len(p) >= 7: wrong["window max"] += window_max(p, 7) != [max(p[i:i + 7]) for i in range(len(p) - 6)]
    sales = [rng.randrange(1000) for _ in range(50)]; wrong["top 10"] += heapq.nlargest(10, sales) != sorted(sales, reverse=True)[:10]
    rm, seen = RunningMedian(), []
    for x in p: rm.add(x); seen.append(x); wrong["running median"] += rm.median() != statistics.median(seen)
print("2,000 random inputs each, answers different from brute force: " + ", ".join(f"{k} {v}" for k, v in wrong.items()))

n = 100_000; orders = [rng.randrange(100, 100_000) for _ in range(n)]
t0 = time.perf_counter(); q = list(range(n))
while q: q.pop(0)
t_list = time.perf_counter() - t0
t0 = time.perf_counter(); q = deque(range(n))
while q: q.popleft()
print(f"\na queue of {n:,} orders taken from the front: list.pop(0) {t_list * 1e3:.0f} ms, deque.popleft() {(time.perf_counter() - t0) * 1e3:.0f} ms")
t0 = time.perf_counter(); rm = RunningMedian()
for x in orders: rm.add(x); rm.median()
t_heap = time.perf_counter() - t0; t0 = time.perf_counter(); srt = []
for x in orders: bisect.insort(srt, x); srt[len(srt) // 2]
t_ins = time.perf_counter() - t0; t0 = time.perf_counter(); part = []
for x in orders[:5_000]: part.append(x); statistics.median(part)
print(f"median after every one of {n:,} orders: two heaps {t_heap * 1e3:.0f} ms, a sorted list with insort {t_ins * 1e3:.0f} ms; sorting again each time: {(time.perf_counter() - t0) * 1e3:.0f} ms for only the first 5,000")
t0 = time.perf_counter(); heapq.nlargest(10, orders); t_h = time.perf_counter() - t0; t0 = time.perf_counter(); sorted(orders, reverse=True)[:10]
print(f"top 10 of {n:,}: heapq.nlargest {t_h * 1e3:.1f} ms, sort everything {(time.perf_counter() - t0) * 1e3:.1f} ms")
