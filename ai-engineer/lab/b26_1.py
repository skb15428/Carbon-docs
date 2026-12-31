# Purpose: a key-value store with transactions: SET, GET, DELETE, COUNT, BEGIN, ROLLBACK, COMMIT, nested. Each open transaction is a layer of changes on top of the one below, so BEGIN costs nothing however big the store is; checked against a store that copies everything on BEGIN, and timed against it.
import copy, random, time
DEL = object()                                                     # a tombstone: “deleted in this transaction”
class KV:
    def __init__(self): self.base, self.layers, self.counts = {}, [], {}       # counts: value → how many keys hold it
    def get(self, k):
        for layer in reversed(self.layers):                                    # newest change wins
            if k in layer: return None if layer[k] is DEL else layer[k]
        return self.base.get(k)
    def _count(self, v, d):
        if v is not None: self.counts[v] = self.counts.get(v, 0) + d
    def set(self, k, v):
        self._count(self.get(k), -1); self._count(v, +1)
        (self.layers[-1] if self.layers else self.base)[k] = v
    def delete(self, k):
        old = self.get(k)
        if old is None: return "NOT FOUND"
        self._count(old, -1)
        if self.layers: self.layers[-1][k] = DEL
        else: del self.base[k]
        return "OK"
    def count(self, v): return self.counts.get(v, 0)                          # O(1): kept up to date on every change
    def begin(self): self.layers.append({})                                    # O(1), however big the store
    def rollback(self):
        if not self.layers: return "NO TRANSACTION"
        top = self.layers.pop()
        for k, v in top.items(): self._count(None if v is DEL else v, -1); self._count(self.get(k), +1)   # undo the counts
        return "OK"
    def commit(self):                                                          # merges the innermost transaction into the one below
        if not self.layers: return "NO TRANSACTION"
        top = self.layers.pop(); below = self.layers[-1] if self.layers else self.base
        for k, v in top.items():
            if v is DEL and below is self.base: below.pop(k, None)
            else: below[k] = v
        return "OK"

class Copying:                                                                 # the obvious version: copy the whole store on BEGIN
    def __init__(self): self.d, self.saved = {}, []
    def get(self, k): return self.d.get(k)
    def set(self, k, v): self.d[k] = v
    def delete(self, k): return "OK" if self.d.pop(k, None) is not None else "NOT FOUND"
    def count(self, v): return sum(1 for x in self.d.values() if x == v)       # O(n)
    def begin(self): self.saved.append(copy.copy(self.d))                      # O(n)
    def rollback(self):
        if not self.saved: return "NO TRANSACTION"
        self.d = self.saved.pop(); return "OK"
    def commit(self):
        if not self.saved: return "NO TRANSACTION"
        self.saved.pop(); return "OK"

db = KV()
for line in ["SET sofa 3", "SET lamp 3", "COUNT 3", "BEGIN", "SET sofa 5", "COUNT 3", "BEGIN", "DELETE lamp", "GET lamp", "COUNT 3",
             "ROLLBACK", "GET lamp", "COUNT 3", "COMMIT", "GET sofa", "ROLLBACK"]:
    cmd, *args = line.split(); out = getattr(db, cmd.lower())(*args)
    print(f"  {line:13} → {'NULL' if out is None and cmd == 'GET' else out if out is not None else ''}")

rng = random.Random(0); a, b = KV(), Copying(); wrong = checked = 0
for _ in range(20_000):                                                        # random commands, both stores, compare every answer
    op = rng.choice(["set"] * 4 + ["delete", "get", "get", "count", "begin", "rollback", "commit"]); k, v = f"k{rng.randrange(30)}", str(rng.randrange(5))
    args = (k, v) if op == "set" else (k,) if op in ("delete", "get") else (v,) if op == "count" else ()
    ra, rb = getattr(a, op)(*args), getattr(b, op)(*args); checked += 1; wrong += ra != rb
print(f"\n20,000 random commands against the copying store: {wrong} different answers of {checked}")

for name, cls in (("copy on BEGIN", Copying), ("layers", KV)):
    s = cls()
    for i in range(100_000): s.set(f"k{i}", str(i % 7))
    t0 = time.perf_counter(); s.begin(); t_begin = time.perf_counter() - t0
    t0 = time.perf_counter(); n = s.count("3"); t_count = time.perf_counter() - t0
    print(f"{name:14} 100,000 keys: BEGIN {t_begin * 1e3:7.3f} ms, COUNT {t_count * 1e3:7.3f} ms ({n:,} keys hold 3)")
s = KV(); s.set("x", "1")
for depth in (0, 10, 100):
    while len(s.layers) < depth: s.begin()
    t0 = time.perf_counter()
    for _ in range(10_000): s.get("x")
    print(f"layers: GET of a key set below {depth:3} open transactions: {(time.perf_counter() - t0) / 10_000 * 1e6:5.2f} µs")
