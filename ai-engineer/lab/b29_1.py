# Purpose: async and await on slow calls: 20 questions to a model that takes 0.5 s each, asked one after another with a normal client, one after another with await (still slow), and all at once with asyncio.gather. Also what forgetting await does.
import asyncio, time, warnings
import httpx
from slowmodel import Model
M = Model(ms=500); URL = M.start(8731); QS = [f"question {i}" for i in range(20)]
def ask_sync(c, q): return c.post(f"{URL}/chat", json={"q": q}).json()["answer"]
async def ask(c, q): return (await c.post(f"{URL}/chat", json={"q": q})).json()["answer"]

t0 = time.perf_counter()
with httpx.Client() as c: a1 = [ask_sync(c, q) for q in QS]
t_sync = time.perf_counter() - t0
async def one_by_one():
    async with httpx.AsyncClient() as c: return [await ask(c, q) for q in QS]   # await inside the loop: each waits for the last
async def together():
    async with httpx.AsyncClient() as c: return await asyncio.gather(*(ask(c, q) for q in QS))
t0 = time.perf_counter(); a2 = asyncio.run(one_by_one()); t_await = time.perf_counter() - t0
M.reset(); t0 = time.perf_counter(); a3 = asyncio.run(together()); t_gather = time.perf_counter() - t0
print(f"20 questions, 0.5 s each:")
print(f"  normal client, one after another   {t_sync:5.2f} s")
print(f"  async, await in a loop              {t_await:5.2f} s   (async alone doesn’t make it concurrent)")
print(f"  async, asyncio.gather               {t_gather:5.2f} s   ({M.peak} requests in flight at once at the server)")
print(f"  same 20 answers, same order: {a1 == list(a2) == list(a3)}")

async def forgot():
    async with httpx.AsyncClient() as c:
        r = ask(c, "where is my sofa?")                                        # no await: just a coroutine object
        print(f"\nforgot await: got {type(r).__name__!r}, not an answer; the request was never sent")
        r.close()
with warnings.catch_warnings(record=True): asyncio.run(forgot())
async def tick():
    t0 = time.perf_counter(); await asyncio.sleep(0); return time.perf_counter() - t0
async def overhead():
    n = 10_000; t0 = time.perf_counter()
    for _ in range(n): await tick()
    return (time.perf_counter() - t0) / n
print(f"the cost of one await on this machine: {asyncio.run(overhead()) * 1e6:.1f} µs, against 500,000 µs for the model to answer")
