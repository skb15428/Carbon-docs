# Purpose: a token budget per user: refuse early when a request could go over, reserve the most it can cost while it runs, and settle the real amount afterwards. With and without the reservation, when 20 requests arrive at once.
import asyncio
from providers import start_both
from gateway import Gateway, GatewayError, two_routes, estimate

north, south = start_both(); north.reset(ms=50, token_ms=1)
ask = lambda i: [{"role": "user", "content": f"Question {i} about returns, please answer in detail."}]
async def day():
    gw = Gateway(two_routes(north, south), budget=2000); stats = {}
    async def user(name, n, gap):
        for i in range(n):
            try: await gw.chat(name, "large", ask(i), 100); stats.setdefault(name, [0, 0])[0] += 1
            except GatewayError as e: stats.setdefault(name, [0, 0])[1] += 1; last = str(e)
            await asyncio.sleep(gap)
        return name, (last if stats[name][1] else "")
    out = await asyncio.gather(user("asha", 8, .05), user("meera", 12, .04), user("ravi", 100, .005))     # ravi's app has a loop
    real = [e["input"] + e["output"] for e in gw.log if e["status"] == 200]
    print(f"budget 2,000 pieces a day each; a request reserves {estimate(ask(0), 100)} (question + max_tokens 100) and really uses {min(real)}–{max(real)}")
    for name, msg in out: print(f"  {name:6}: {stats[name][0]:3} answered, {stats[name][1]:3} refused, used {gw.used[name]:5,}{'   last refusal: ' + msg if msg else ''}")
asyncio.run(day())

async def burst(reserve):
    gw = Gateway(two_routes(north, south), budget=2000, reserve=reserve); gw.used["ravi"] = 1500          # 500 pieces left
    R = await asyncio.gather(*[gw.chat("ravi", "large", ask(i), 100) for i in range(20)], return_exceptions=True)
    return sum(isinstance(r, dict) for r in R), gw.used["ravi"]
print("\n20 requests at the same moment, 500 pieces left:")
for reserve in (False, True):
    n, used = asyncio.run(burst(reserve))
    print(f"  {'check, then count afterwards' if not reserve else 'reserve first, settle after':29}: {n:2} answered, used {used:,} of 2,000 ({used - 2000:+,})")
