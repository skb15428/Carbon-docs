# Purpose: exercise solution: an LRU cache whose entries also expire after a time to live. Time comes from a clock passed in, so tests can move it by hand; when the cache is full, an expired entry is thrown out before a live one. Checked against a slow, obvious version on 30,000 random calls.
import heapq, random
from collections import OrderedDict
class TTLCache:
    def __init__(self, cap, ttl, clock): self.cap, self.ttl, self.now, self.d, self.exp = cap, ttl, clock, OrderedDict(), []   # exp: heap of (expiry, key)
    def _alive(self, k): return k in self.d and self.d[k][1] > self.now()
    def get(self, k):
        if k in self.d and not self._alive(k): del self.d[k]                   # expired: gone, a miss
        if k not in self.d: return None
        self.d.move_to_end(k); return self.d[k][0]
    def put(self, k, v, ttl=None):
        e = self.now() + (ttl if ttl is not None else self.ttl)
        if k in self.d: self.d[k] = (v, e); self.d.move_to_end(k)
        else:
            if len(self.d) >= self.cap: self._make_room()
            self.d[k] = (v, e)
        heapq.heappush(self.exp, (e, k))
    def _make_room(self):
        while self.exp and self.exp[0][0] <= self.now():                       # expired entries first, oldest expiry first
            e, k = heapq.heappop(self.exp)
            if k in self.d and self.d[k][1] == e: del self.d[k]; return       # skip heap entries that were overwritten
        self.d.popitem(last=False)                                             # none expired: the least recently used
        if len(self.exp) > 4 * self.cap: self.exp = [(e, k) for e, k in self.exp if k in self.d and self.d[k][1] == e]; heapq.heapify(self.exp)
class Slow:                                                                    # obvious version: scan everything
    def __init__(self, cap, ttl, clock): self.cap, self.ttl, self.now, self.items = cap, ttl, clock, []   # [key, value, expiry], oldest use first
    def _find(self, k): return next((i for i, it in enumerate(self.items) if it[0] == k), None)
    def get(self, k):
        i = self._find(k)
        if i is None: return None
        it = self.items.pop(i)
        if it[2] <= self.now(): return None
        self.items.append(it); return it[1]
    def put(self, k, v, ttl=None):
        e = self.now() + (ttl if ttl is not None else self.ttl); i = self._find(k)
        if i is not None: self.items.pop(i)
        elif len(self.items) >= self.cap:
            dead = [j for j, it in enumerate(self.items) if it[2] <= self.now()]
            self.items.pop(min(dead, key=lambda j: (self.items[j][2], j)) if dead else 0)
        self.items.append([k, v, e])

t = [0.0]; clock = lambda: t[0]
c = TTLCache(2, ttl=10, clock=clock)
c.put("sofa", "₹42,000"); t[0] = 5; c.put("lamp", "₹1,800"); assert c.get("sofa") == "₹42,000"
t[0] = 11; assert c.get("sofa") is None, "expired after 10 s"
c.put("rug", "₹6,500"); c.put("desk", "₹15,000"); assert c.get("lamp") is None and c.get("rug") == "₹6,500"   # lamp evicted (least recently used)
c.put("chair", "₹3,200", ttl=1); assert c.get("desk") is None                                                   # full, nothing expired: desk (least recently used) goes
t[0] = 12.5; c.put("bed", "₹55,000"); assert c.get("chair") is None and c.get("rug") == "₹6,500", "the expired chair went, not the rug"
print("hand-written cases: expiry, LRU order, expired-first eviction: right")
rng = random.Random(0); wrong = 0
for cap in (1, 3, 10):
    t[0] = 0; a, b = TTLCache(cap, 20, clock), Slow(cap, 20, clock)
    for _ in range(10_000):
        t[0] += rng.choice([0, 0, 1, 3]); k = rng.randrange(15)
        if rng.random() < .5: ttl = rng.choice([None, 5, 50]); a.put(k, k, ttl); b.put(k, k, ttl)
        else: wrong += a.get(k) != b.get(k)
print(f"30,000 random calls with a moving clock: {wrong} answers different from the slow version")
assert wrong == 0
print("everything right")
