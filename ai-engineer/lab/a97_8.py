# Purpose: the exercise: the control for a canary release. After each interval it gets the numbers of both versions and decides: next step, wait, or back at once. Tested with a healthy version, a bad one, one that only fails for one group, and with too little traffic.
import random
from math import sqrt
class Canary:
    STEPS = (1, 5, 25, 50, 100)
    def __init__(s, rails, least=400, worst=None): s.rails, s.least, s.worst, s.k, s.sum, s.state, s.log = rails, least, worst or {}, 0, {}, "running", []          # rails: {number: how many times worse is allowed}; worst: absolute limits
    @property
    def share(s): return 0 if s.state == "back" else s.STEPS[s.k]
    def tell(s, new, old):          # new, old: {"n": requests, number: how many of them bad, …}
        if s.state != "running": return s.state
        for side, d in (("new", new), ("old", old)):
            for k, v in d.items(): s.sum[side, k] = s.sum.get((side, k), 0) + v
        n, m = s.sum["new", "n"], s.sum["old", "n"]
        for rail, times in s.rails.items():
            a, b = s.sum["new", rail] / max(1, n), s.sum["old", rail] / max(1, m); e = sqrt(max(b, 1 / max(m, 1)) * (1 / max(1, n) + 1 / max(1, m)))
            if (n >= 50 and a > b * times and a - b > 3 * e) or (n >= 50 and a > s.worst.get(rail, 9) + 3 * sqrt(s.worst.get(rail, 9) / n)): s.state = "back"; s.log.append(f"back at {s.STEPS[s.k]}%: {rail} {a:.1%} instead of {b:.1%} after {n} requests"); return s.state
        if n >= s.least * (1 + s.k): s.k += 1; s.log.append(f"→ {s.STEPS[s.k]}%"); s.sum = {}
        if s.STEPS[s.k] == 100: s.state = "done"
        return s.state
def drive(new, old, per=1000, rounds=200, seed=1):
    r = random.Random(seed); c = Canary({"errors": 1.5, "wants a person": 1.2}, worst={"errors": .10}); hit = 0; bad = lambda n, p: sum(r.random() < p for _ in range(n))
    for i in range(1, rounds + 1):
        n = round(per * c.share / 100); m = per - n; x = {"n": n, **{k: bad(n, p) for k, p in new.items()}}; hit += x["errors"]
        if c.tell(x, {"n": m, **{k: bad(m, p) for k, p in old.items()}}) != "running": break
    print(f"  {c.state} after {i} rounds, {hit} errors with customers: " + ", ".join(c.log)); return c.state, i, hit
OLD = {"errors": .02, "wants a person": .12}
if __name__ == "__main__":
    print("healthy"); assert drive(dict(OLD), OLD)[0] == "done"; print("errors three times as high"); assert drive({**OLD, "errors": .06}, OLD)[0] == "back"
    print("no errors, but half as many again want a person"); assert drive({**OLD, "wants a person": .18}, OLD)[0] == "back"; print("broken completely"); s, i, h = drive({**OLD, "errors": .9}, OLD); assert s == "back" and h < 100
    print("only 50 requests per round: it waits instead of guessing"); assert drive(dict(OLD), OLD, per=50, rounds=30)[0] == "running"
