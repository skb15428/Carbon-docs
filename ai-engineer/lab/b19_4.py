# Purpose: send more and more users to two servers until each one breaks: the one that answers one at a time, and our batching one with 8 seats.
import asyncio, random, time, httpx
from llmserve import start, start_mini, stop, astream
import shop
QS = [q for q, *_ in shop.Q]

async def load(url, rate, secs=40, seed=0):
    """Users arrive at random (on average `rate` a second) for `secs` seconds; each wants 32 pieces."""
    rnd = random.Random(seed); tasks = []
    async with httpx.AsyncClient(timeout=None, limits=httpx.Limits(max_connections=1000)) as c:
        t0 = time.time(); t = 0
        while (t := t + rnd.expovariate(rate)) < secs:
            await asyncio.sleep(max(0, t0 + t - time.time()))
            tasks.append(asyncio.create_task(astream(url, rnd.choice(QS), 32, c)))
        res = await asyncio.gather(*tasks); took = time.time() - t0
    q = lambda xs, f: sorted(xs)[min(len(xs) - 1, int(f * len(xs)))]
    first = [r["ttft"] for r in res]
    return {"n": len(res), "p50": q(first, .5), "p95": q(first, .95), "all95": q([r["total"] for r in res], .95),
            "words": sum(r["pieces"] for r in res) / took}

def table(name, url, rates):
    print(f"{name}\n users/s | asked | first piece p50 | p95     | whole answer p95 | pieces/s served")
    for rate in rates:
        r = asyncio.run(load(url, rate))
        ok = "ok" if r["p95"] <= 2 else "BROKEN"
        print(f"  {rate:4.1f}   | {r['n']:4}  | {r['p50']:6.1f} s       | {r['p95']:5.1f} s | {r['all95']:6.1f} s         | {r['words']:5.1f}   {ok}")

p, url, _ = start(port=8031)
try: table("one at a time (llama.cpp server)", url, (0.2, 0.4, 0.5, 0.6, 0.8))
finally: stop(p)
p, url, _ = start_mini(seats=8, port=8032)
try: table("\n8 seats, batching (minivllm.py)", url, (0.5, 1.0, 1.5, 2.0, 2.5, 3.0))
finally: stop(p)
print("\nbroken = the slowest 5% wait more than 2 s for their first piece")
