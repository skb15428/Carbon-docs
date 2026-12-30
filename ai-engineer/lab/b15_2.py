# Purpose: step 2: timeouts. 2% of the requests never get an answer. Without a timeout the whole batch waits for ever; with one, those few fail fast and the rest is fine. And why a deadline for the whole call is different from a timeout per try.
import asyncio, time, httpx
import llmfake as F
async def batch(url, timeout, n=200, gate=16):
    g = asyncio.Semaphore(gate); out = []
    async with httpx.AsyncClient(timeout=timeout) as c:
        async def one(i):
            async with g:
                t = time.perf_counter()
                try: r = await c.post(url, json={"max_tokens": 20}); out.append(("ok" if r.status_code == 200 else str(r.status_code), time.perf_counter() - t))
                except httpx.TimeoutException: out.append(("timeout", time.perf_counter() - t))
        try: await asyncio.wait_for(asyncio.gather(*(one(i) for i in range(n))), 30)
        except asyncio.TimeoutError: return None, out
    return True, out
async def main():
    url = F.start(8798)
    for name, to in (("no timeout", None), ("timeout 5 s", 5.), ("timeout 1 s", 1.)):
        F.reset(hang=.02); t = time.perf_counter(); done, out = await batch(url, to); t = time.perf_counter() - t; ok = sorted(d for k, d in out if k == "ok")
        print(f"{name:12} {'finished' if done else 'STILL WAITING after 30 s':26} {t:5.1f} s   answered {len(ok):3}   timed out {sum(k == 'timeout' for k, _ in out):2}   refused (429) {sum(k == '429' for k, _ in out):2}   slowest answered {ok[-1]:.2f} s")
    F.reset(ms=1500); start = time.perf_counter(); deadline = start + 2.5; tries = 0
    async with httpx.AsyncClient() as c:
        while (left := deadline - time.perf_counter()) > 0:
            tries += 1
            try: await c.post(url, json={"max_tokens": 5}, timeout=min(1., left)); break
            except httpx.TimeoutException: pass
    print(f"\na service that now takes 1.5 s; 1 s per try, but 2.5 s for the whole call: {tries} tries, gave up after {time.perf_counter() - start:.1f} s (without the deadline: 3 tries, then waiting between them, more than 3 s)")
asyncio.run(main())
