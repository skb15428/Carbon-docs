# Purpose: exercise solution: a circuit breaker in the gateway. After 3 failures in a row north is skipped for 2 s, then one request tries it again. Compared with plain fallback while north hangs for 3 s.
import asyncio, time, numpy as np
from providers import start_both
from gateway import Gateway, two_routes

class Breaker(Gateway):
    def __init__(s, *a, fails=3, rest=2., **k): super().__init__(*a, **k); s.fails, s.rest, s.state = fails, rest, {}
    def usable(s, a):
        st = s.state.setdefault(a.name, dict(bad=0, until=0., trial=False))
        if st["bad"] < s.fails: return True                       # closed: everything goes through
        if time.monotonic() < st["until"] or st["trial"]: return False   # open: skip it (or one trial is already on its way)
        st["trial"] = True; return True                            # half open: let exactly one request try
    def report(s, a, ok):
        st = s.state.setdefault(a.name, dict(bad=0, until=0., trial=False)); st["trial"] = False
        if ok: st["bad"] = 0
        else: st["bad"] += 1; st["until"] = time.monotonic() + s.rest if st["bad"] >= s.fails else st["until"]

north, south = start_both(); north.reset(ms=60, token_ms=1); south.reset(ms=60, token_ms=1)
async def run(gw, n=300, every=.02):                                # 300 requests over 6 s; north hangs from second 1 to 4
    t = time.monotonic(); north.cfg["hang"] = (t + 1, t + 4); north.bill["requests"] = 0
    async def one(i): await asyncio.sleep(i * every); return await gw.chat("asha", "large", [{"role": "user", "content": f"q{i}"}], 30)
    R = await asyncio.gather(*[one(i) for i in range(n)]); ms = [r["ms"] for r in R]
    return np.percentile(ms, 50), np.percentile(ms, 95), sum(r["ms"] > 900 for r in R), north.bill["requests"]
print(f"{'':28} | half wait under | slowest 5% | waited > 0.9 s | sent to north")
res = {}
for name, gw in (("fallback after a 1 s timeout", Gateway(two_routes(north, south), timeout=1.)), ("… plus a circuit breaker", Breaker(two_routes(north, south), timeout=1.))):
    res[name] = asyncio.run(run(gw)); p50, p95, slow, sent = res[name]
    print(f"{name:28} | {p50:8.0f} ms     | {p95:6.0f} ms  | {slow:6}         | {sent:5}")
a, b = res.values()
print(f"50 requests arrive each second; the first 3 timeouts only come back after 1 s, so about 50 were already waiting when the breaker opened")
assert b[2] < a[2] / 2, "the breaker should spare most requests the 1 s wait"
assert b[3] < a[3], "and send fewer requests to the hanging provider"
print("everything right")
