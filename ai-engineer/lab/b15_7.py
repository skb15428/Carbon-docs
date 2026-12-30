# Purpose: solution to the exercise: a hedged request. If no answer has come by the time 95% normally have, send the same request again and take whichever answers first; cancel the other. Measured on a service where 5% of the answers take five times as long.
import asyncio, statistics, time, httpx
import llmfake as F
async def once(c, url): t = time.perf_counter(); await c.post(url, json={"max_tokens": 1}); return time.perf_counter() - t
async def hedged(c, url, after):
    t = time.perf_counter(); a = asyncio.create_task(c.post(url, json={"max_tokens": 1})); done, _ = await asyncio.wait({a}, timeout=after); extra = 0
    if not done: b = asyncio.create_task(c.post(url, json={"max_tokens": 1})); extra = 1; done, rest = await asyncio.wait({a, b}, return_when=asyncio.FIRST_COMPLETED); [x.cancel() for x in rest]
    return time.perf_counter() - t, extra
def pct(x, p): x = sorted(x); return x[int(p / 100 * (len(x) - 1))]
async def main():
    url = F.start(8794)
    async with httpx.AsyncClient(timeout=30, limits=httpx.Limits(max_connections=200)) as c:
        F.reset(ms=200, token_ms=0, slow=.05, capacity=1000, seed=0); g = asyncio.Semaphore(20); A = []
        async def a():
            async with g: A.append(await once(c, url))
        await asyncio.gather(*(a() for _ in range(600))); cut = pct(A, 95)
        F.reset(ms=200, token_ms=0, slow=.05, capacity=1000, seed=0); B = []
        async def b():
            async with g: B.append(await hedged(c, url, cut))
        await asyncio.gather(*(b() for _ in range(600)))
    print(f"600 requests, 5% of them five times as slow. Hedge after {cut * 1000:.0f} ms (the 95th percentile)")
    print(f"   one request:  median {pct(A, 50) * 1000:4.0f} ms, 99th percentile {pct(A, 99) * 1000:5.0f} ms")
    print(f"   hedged:       median {pct([x for x, _ in B], 50) * 1000:4.0f} ms, 99th percentile {pct([x for x, _ in B], 99) * 1000:5.0f} ms, extra requests {sum(e for _, e in B) / len(B):.1%}")
    assert pct([x for x, _ in B], 99) < pct(A, 99); print("everything right")
asyncio.run(main())
