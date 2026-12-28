# Purpose: the exercise: an administrator for pages. Hands them out one by one, shares them between people, copies before somebody writes into a shared page, and takes them back only when the last reader has gone. Tested with 20,000 random actions: no page twice, none lost.
import random
class Manager:
    def __init__(s, pages, size=16): s.size, s.free, s.count, s.table, s.n = size, list(range(pages)), {}, {}, {}
    def _take(s): p = s.free.pop(); s.count[p] = 1; return p
    def _drop(s, p):
        s.count[p] -= 1
        if s.count[p] == 0: del s.count[p]; s.free.append(p)
    def need(s, who): return int(s.n.get(who, 0) % s.size == 0 or s.count[s.table[who][-1]] > 1)          # does the next token need a new page?
    def add(s, who):
        if s.need(who) > len(s.free): return False
        t = s.table.setdefault(who, []); n = s.n.get(who, 0)
        if n % s.size == 0: t.append(s._take())
        elif s.count[t[-1]] > 1: old = t[-1]; t[-1] = s._take(); s._drop(old)
        s.n[who] = n + 1; return True
    def fork(s, a, b): assert b not in s.table; s.table[b] = list(s.table[a]); s.n[b] = s.n[a]; [s.count.__setitem__(p, s.count[p] + 1) for p in s.table[b]]
    def leave(s, who): [s._drop(p) for p in s.table.pop(who)]; del s.n[who]
    def check(s, pages):
        seen = {}
        for t in s.table.values():
            for p in t: seen[p] = seen.get(p, 0) + 1
        assert seen == s.count and not set(seen) & set(s.free) and len(seen) + len(s.free) == pages and all(len(t) == -(-s.n[w] // s.size) for w, t in s.table.items())
if __name__ == "__main__":
    r, m, k, refused, most = random.Random(0), Manager(200), 0, 0, 0
    for i in range(20000):
        W = list(m.table); a = r.random()
        if a < .04 or not W: k += 1; m.add(f"p{k}")
        elif a < .06: k += 1; m.fork(r.choice(W), f"p{k}")
        elif a < .09: m.leave(r.choice(W))
        else: refused += not m.add(r.choice(W))
        most = max(most, 200 - len(m.free)); i % 50 or m.check(200)
    m.check(200); print(f"20,000 actions, {k} people, at most {most} of 200 pages in use, {refused} times “no page free”: everything is right"); [m.leave(w) for w in list(m.table)]; assert len(m.free) == 200 and not m.count; print("everybody has gone: all 200 pages are free again")
    m = Manager(10); [m.add("a") for _ in range(20)]; m.fork("a", "b"); assert len(m.free) == 8; m.add("b"); assert len(m.free) == 7 and m.table["a"][0] == m.table["b"][0] and m.table["a"][1] != m.table["b"][1]; m.leave("a"); assert len(m.free) == 8; print("four checks on sharing and copying passed")
