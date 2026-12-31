# Purpose: fallback on failure: when north fails, the gateway retries once or moves to south. What each saves, what it costs, and the two cases where it must NOT fall back.
import asyncio, time, numpy as np
from providers import start_both
from gateway import Gateway, GatewayError, two_routes, Adapter

north, south = start_both()
R = two_routes(north, south); only_north = {"large": R["large"][:1]}
msgs = lambda i: [{"role": "user", "content": f"Question {i}: can I return a kettle?"}]
async def run(gw, n=200, every=0.02):                                  # 200 requests over 4 seconds
    async def one(i):
        await asyncio.sleep(i * every)
        try: return await gw.chat("asha", "large", msgs(i), 30)
        except GatewayError as e: return e
    out = await asyncio.gather(*[one(i) for i in range(n)]); ok = [r for r in out if isinstance(r, dict)]
    return dict(ok=len(ok) / n, south=sum(r["provider"] == "south" for r in ok) / max(len(ok), 1),
                p95=np.percentile([r["ms"] for r in ok], 95) if ok else 0, cost=sum(r["cost"] for r in ok) / max(len(ok), 1) * 1000)
def table(title, setups, before=lambda: None):
    print(f"\n{title}\n {'':24}| answered | by south | slowest 5% | ₹ per 1,000 answers")
    for name, gw in setups:
        south.reset(); before(); r = asyncio.run(run(gw))
        print(f" {name:24}| {r['ok']:7.0%}  | {r['south']:7.0%}  | {r['p95']:6.0f} ms  | ₹{r['cost']:5.2f}")

north.reset(fail=.3)
table("north fails 30% of requests at random (503)", [("north only", Gateway(only_north)), ("north, 1 retry", Gateway(only_north, retries=1)), ("north, then south", Gateway(R))])
north.reset()
def outage(): t = time.monotonic(); north.cfg["down"] = (t + 1, t + 3)
table("north down from second 1 to second 3", [("north only", Gateway(only_north)), ("north, 1 retry", Gateway(only_north, retries=1)), ("north, then south", Gateway(R))], before=outage)

north.reset(ms=8000)                                                    # north hangs: answers after 8 s
table("north hangs for 8 s; the gateway gives up after 1 s", [("timeout 1 s, then south", Gateway(R, timeout=1.))])

north.reset(); wrong = {"large": [Adapter("north", north.url, "north-large", "key-expired", "openai"), R["large"][1]]}   # an old key: our own mistake
gw = Gateway(wrong); south.reset()
try: asyncio.run(gw.chat("asha", "large", msgs(0), 30))
except GatewayError as e: print(f"\nwrong key for north: the app gets {e.status} “{e}”; south was asked {south.bill['requests']} times")
gw = Gateway(wrong, fallback_on=(401, 429, 500, 502, 503, 504)); south.reset()
asyncio.run(gw.chat("asha", "large", msgs(0), 30)); print(f"if 401 also falls back: the app gets an answer, south was asked {south.bill['requests']} time, and nobody notices the broken key")
