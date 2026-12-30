# Purpose: solution to the exercise: a forecast with a time limit, a fuse and a way out. If the model fails five times in a row, it isn't asked at all for a while.
import concurrent.futures as cf, time
class Safe:
    def __init__(s, model, rules, limit=.05, fails=5, rest=2.): s.model, s.rules, s.limit, s.fails, s.rest, s.bad, s.until, s.pool, s.count = model, rules, limit, fails, rest, 0, 0., cf.ThreadPoolExecutor(8), {"model": 0, "rules": 0}
    def ask(s, x):
        if time.time() >= s.until:
            try: a = s.pool.submit(s.model, x).result(timeout=s.limit); s.bad = 0; s.count["model"] += 1; return a, "model"
            except Exception: s.bad += 1; s.until = time.time() + s.rest if s.bad >= s.fails else 0.
        s.count["rules"] += 1; return s.rules(x), "rules"
if __name__ == "__main__":
    state = {"slow": False}
    def model(x): time.sleep(.2 if state["slow"] else .001); return x > 3
    S = Safe(model, lambda x: x > 5, rest=.5); print("normal:", S.ask(4)); state["slow"] = True; t = time.time(); [S.ask(4) for _ in range(5)]; a = time.time() - t; t = time.time(); [S.ask(4) for _ in range(100)]; b = time.time() - t
    print(f"slow: five attempts took {a * 1000:.0f} ms, then the fuse: 100 requests in {b * 1000:.2f} ms, all from the rules"); state["slow"] = False; time.sleep(.55); r = S.ask(4); print("after the rest:", r, S.count); assert r == (True, "model") and b < .05
