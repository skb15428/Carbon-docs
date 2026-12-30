# Purpose: all of them work from the same board: currency, period, list of suppliers. In the middle the planner corrects the period from 2025 to 2026. Who's still calculated with the old one? Three kinds of board, 1,000 reports, and how many contradict themselves in the end.
import random
class Board:
    def __init__(s): s.v = {}          # name → (value, version, made from: {name: version})
    def get(s, k): return s.v[k][0], s.v[k][1]
    def put(s, k, x, made=None, seen=None):          # seen: the version you've read; if there's a newer one meanwhile: no
        now = s.v.get(k, (None, 0, {}))[1]
        if seen is not None and seen != now: return False
        s.v[k] = (x, now + 1, made or {}); return True
    def stale(s): return [k for k, (_, _, m) in s.v.items() if any(s.v[j][1] != n for j, n in m.items())]          # made from something that's changed since
def report(kind, workers=8, seed=0):
    r = random.Random(seed); b = Board(); b.put("period", 2025); T = [(r.uniform(0, 60), "read", i) for i in range(workers)]; T += [(t + r.uniform(20, 60), "write", i) for t, _, i in T]; T += [(r.uniform(20, 70), "correct", None)] if r.random() < .6 else []; seen, again = {}, 0          # in 60% of the reports the planner corrects something on the way
    for t, what, i in sorted(T, key=lambda x: x[0]):
        if what == "read": seen[i] = b.get("period")
        elif what == "correct": b.put("period", 2026)
        else: b.put(f"part{i}", seen[i][0], {"period": seen[i][1]})
    if kind == "board with origin":
        while S := b.stale():
            for k in S: v, n = b.get("period"); b.put(k, v, {"period": n}); again += 1          # only what's made from the old one is done again
    if kind == "chat":          # everybody only knows what was said when he was listening; the correction's overlooked now and then even by those who come later
        for i in range(workers): b.v[f"part{i}"] = (b.v[f"part{i}"][0] if r.random() > .08 else 2025, 1, {})
    vals = {b.get(f"part{i}")[0] for i in range(workers)}; return len(vals) > 1 or vals != {b.get("period")[0]}, again
def two_writers(kind, seed): r = random.Random(seed); b = Board(); b.put("list", ()); L = [(r.uniform(0, 30), i) for i in range(6)]; E = sorted([(t, 0, i) for t, i in L] + [(t + r.uniform(2, 15), 1, i) for t, i in L]); have, tries = {}, 0; return run(b, E, have, kind)
def run(b, E, have, kind):          # six agents each add one supplier to the same list: read, think, write back
    tries = 0
    while E:
        t, w, i = E.pop(0)
        if w == 0: have[i] = b.get("list"); continue
        x, n = have[i]
        if kind == "simply write": b.put("list", x + (i,))
        elif not b.put("list", x + (i,), seen=n): tries += 1; have[i] = b.get("list"); E.append((t + 1, 1, i)); E.sort()
    return len(b.get("list")[0]), tries
if __name__ == "__main__":
    print("1,000 reports by 8 workers; in 60% of them the period's corrected on the way\n\nboard                | reports that contradict themselves | parts done again, per report")
    for k in ("chat", "shared board", "board with origin"): R = [report(k, seed=s) for s in range(1000)]; print(f"{k:21}| {sum(a for a, _ in R) / 1000:34.0%} | {sum(b for _, b in R) / 1000:.1f}")
    print("\nsix agents each add a supplier to the same list:"); [print(f"   {k:30} {sum(a for a, _ in R) / 1000:.1f} of 6 arrive, {sum(b for _, b in R) / 1000:.1f} times written again") for k in ("simply write", "only if nobody was faster") for R in [[two_writers(k, s) for s in range(1000)]]]
