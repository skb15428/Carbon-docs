# Purpose: step 1: how many at once? 200 requests to a service that takes 16 at a time and answers the rest with 429. All at once, or with a semaphore of 1, 4, 16, 64.
import asyncio, time, httpx
import llmfake as F
async def run(limit, n=200):
    F.reset(); url = F.start(8799) if not hasattr(run, "url") else run.url; run.url = url; gate = asyncio.Semaphore(limit) if limit else None; codes = []
    async with httpx.AsyncClient(timeout=30, limits=httpx.Limits(max_connections=None)) as c:
        async def one(i):
            if gate:
                async with gate: r = await c.post(url, json={"prompt": f"q{i}", "max_tokens": 20})
            else: r = await c.post(url, json={"prompt": f"q{i}", "max_tokens": 20})
            codes.append(r.status_code)
        t = time.perf_counter(); await asyncio.gather(*(one(i) for i in range(n))); t = time.perf_counter() - t
    return t, codes.count(200), codes.count(429), F.STATS["most"]
async def main():
    print(f"{'at once':10}{'time':>8}{'answered':>10}{'refused (429)':>15}{'most the service saw':>23}")
    for limit in (None, 64, 16, 4, 1): t, ok, no, most = await run(limit); print(f"{str(limit or 'no limit'):10}{t:7.1f}s{ok:10}{no:15}{most:23}")
asyncio.run(main())
