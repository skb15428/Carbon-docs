# Purpose: an LRU cache written by hand: a dict for finding a key and a doubly linked list for the order of use, so get and put are O(1). Checked against OrderedDict on 100,000 random calls, timed against a version that keeps the order in a plain list, and its hit rate measured on product-page views.
import random, time
from collections import OrderedDict
class Node:
    __slots__ = ("k", "v", "prev", "next")
    def __init__(self, k=None, v=None): self.k, self.v, self.prev, self.next = k, v, None, None
class LRU:
    def __init__(self, cap):
        self.cap, self.map = cap, {}; self.head, self.tail = Node(), Node()      # two dummy ends: no special cases for empty lists
        self.head.next, self.tail.prev = self.tail, self.head
    def _unlink(self, n): n.prev.next, n.next.prev = n.next, n.prev
    def _front(self, n): n.prev, n.next = self.head, self.head.next; self.head.next.prev = n; self.head.next = n
    def get(self, k):
        n = self.map.get(k)
        if n is None: return None
        self._unlink(n); self._front(n); return n.v                               # used now: move to the front
    def put(self, k, v):
        if self.cap == 0: return
        if k in self.map: n = self.map[k]; n.v = v; self._unlink(n); self._front(n); return
        if len(self.map) == self.cap: old = self.tail.prev; self._unlink(old); del self.map[old.k]   # evict the least recently used
        n = Node(k, v); self.map[k] = n; self._front(n)
class Ref:                                                                        # the same rules with OrderedDict, to check against
    def __init__(self, cap): self.cap, self.d = cap, OrderedDict()
    def get(self, k):
        if k not in self.d: return None
        self.d.move_to_end(k); return self.d[k]
    def put(self, k, v):
        if self.cap == 0: return
        self.d[k] = v; self.d.move_to_end(k)
        if len(self.d) > self.cap: self.d.popitem(last=False)
class ListLRU(Ref):                                                               # order kept in a list: list.remove is O(n)
    def __init__(self, cap): self.cap, self.d, self.order = cap, {}, []
    def get(self, k):
        if k not in self.d: return None
        self.order.remove(k); self.order.append(k); return self.d[k]
    def put(self, k, v):
        if k in self.d: self.order.remove(k)
        elif len(self.d) == self.cap: del self.d[self.order.pop(0)]
        self.d[k] = v; self.order.append(k)

rng = random.Random(0); wrong = 0
for cap in (0, 1, 2, 5, 50):
    a, b = LRU(cap), Ref(cap)
    for _ in range(20_000):
        k = rng.randrange(80)
        if rng.random() < .5: a.put(k, k * 10); b.put(k, k * 10)
        else: wrong += a.get(k) != b.get(k)
print(f"100,000 random calls, capacities 0, 1, 2, 5 and 50: {wrong} answers different from OrderedDict")

for cap in (1_000, 10_000):
    keys = [rng.randrange(cap * 2) for _ in range(20_000)]
    for name, cls in (("linked list", LRU), ("plain list", ListLRU)):
        c = cls(cap)
        for k in range(cap): c.put(k, k)
        t0 = time.perf_counter()
        for k in keys:
            if c.get(k) is None: c.put(k, k)
        print(f"capacity {cap:6,}  {name:11}: {(time.perf_counter() - t0) / len(keys) * 1e6:7.2f} µs a call")

weights = [1 / (r + 1) for r in range(10_000)]                                     # 10,000 products, a few far more popular (Zipf)
views = rng.choices(range(10_000), weights, k=200_000)
for cap in (10, 100, 1_000, 5_000):
    c, hits = LRU(cap), 0
    for p in views:
        if c.get(p) is None: c.put(p, f"page {p}")
        else: hits += 1
    print(f"cache of {cap:5,} of 10,000 product pages ({cap / 100:4.1f}%): hit rate {hits / len(views):.0%}")
