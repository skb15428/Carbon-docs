# Purpose: solution to the exercise: a click model that learns on the fly: names straight into drawers, a careful step for frequent ones, saving and loading, and a guard against broken counters.
import math, json, zlib
class Clicks:
    def __init__(s, bits=18, step=.1, start=.02): s.k, s.a, s.w, s.n, s.b, s.seen, s.clicks, s.sum = 1 << bits, step, {}, {}, math.log(start / (1 - start)), 0, 0, 0.
    def _I(s, x): return [zlib.crc32(f"{k}={v}".encode()) % s.k for k, v in sorted(x.items())]
    def guess(s, x): z = s.b + sum(s.w.get(i, 0.) for i in s._I(x)); return 1 / (1 + math.exp(-max(-30, min(30, z))))
    def learn(s, x, y):
        p = s.guess(x); g = p - y; s.seen += 1; s.clicks += y; s.sum += p; s.b -= s.a * g / math.sqrt(1 + s.seen * p * (1 - p))
        for i in s._I(x): s.n[i] = s.n.get(i, 0.) + g * g; s.w[i] = s.w.get(i, 0.) - s.a * g / math.sqrt(.1 + s.n[i])          # the more often seen, the smaller the step
        return p
    def batch(s, rows, z=6.):          # → False: these labels can't be right, not learned
        e = sum(s.guess(x) for x, _ in rows); c = sum(y for _, y in rows)
        if s.seen > 2000 and abs(c - e) > z * math.sqrt(max(e, 1)): return False
        [s.learn(x, y) for x, y in rows]; return True
    def save(s): return json.dumps(dict(w=list(s.w.items()), n=list(s.n.items()), b=s.b, seen=s.seen, clicks=s.clicks, sum=s.sum))
    def load(s, t): d = json.loads(t); s.w, s.n = dict(d["w"]), dict(d["n"]); s.b, s.seen, s.clicks, s.sum = d["b"], d["seen"], d["clicks"], d["sum"]; return s
if __name__ == "__main__":
    import random
    r = random.Random(0); ad = {f"a{i}": r.gauss(0, .8) for i in range(50)}; true = lambda x: 1 / (1 + math.exp(3.2 - ad[x["ad"]] - (1.2 if (x["city"], x["subject"]) == ("Pune", "chess") else 0))); draw = lambda: (lambda c, k: {"ad": f"a{r.randrange(50)}", "city": c, "subject": k, "city×subject": c + k})(r.choice(["Pune", "Delhi", "Kochi"]), r.choice(["chess", "shoes"])); m = Clicks()
    R = [[(x, int(r.random() < true(x))) for x in (draw() for _ in range(500))] for _ in range(160)]; assert all(m.batch(b) for b in R); T = [draw() for _ in range(3000)]; err = sum(abs(m.guess(x) - true(x)) for x in T) / 3000; lazy = sum(abs(.05 - true(x)) for x in T) / 3000; print(f"80,000 impressions: middle distance from the truth {err:.3f} (always the average: {lazy:.3f}), guessed/real {m.sum / m.clicks:.2f}, {len(m.w)} weights"); assert err < .4 * lazy
    pc, ds = ({"ad": "a1", "city": "Pune", "subject": k, "city×subject": "Pune" + k} for k in ("chess", "shoes")); assert m.guess(pc) > 2 * m.guess(ds)
    before = m.guess(pc); big = [(x, 0) for b in R[:8] for x, _ in b]; assert not m.batch(big) and m.guess(pc) == before; print("4,000 impressions without a single click → not learned, somebody's rung"); c = Clicks().load(m.save()); x, y = R[0][0]; assert c.guess(x) == m.guess(x) and c.learn(x, y) == m.learn(x, y) and abs(c.guess(x) - m.guess(x)) < 1e-12; print("everything right")
