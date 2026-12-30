# Purpose: step 5: cancelling. The customer closes the window after one second. If the task that reads the stream is cancelled, the line closes and the service stops writing; if it's forgotten, it reads to the end, and someone pays. Then: two at once, take the first, cancel the other.
import asyncio, json, time, httpx
import llmfake as F
async def read_all(c, url, n=200, stream=True, slow=False):
    h = {"x-slow": "1"} if slow else {}          # the second provider happens to be slow today
    if not stream: return (await c.post(url, json={"max_tokens": n}, headers=h)).status_code
    async with c.stream("POST", url, json={"max_tokens": n, "stream": True}, headers=h) as r:
        async for line in r.aiter_lines(): pass
async def customer_leaves(c, url, cancel):
    task = asyncio.create_task(read_all(c, url)); await asyncio.sleep(1.0)          # the page shows the first second, then the customer goes
    if cancel: task.cancel()          # leaving "async with" on the way out closes the line
    await asyncio.sleep(4.5); return F.STATS["tokens"]
async def race(c, url, stream):
    a, b = asyncio.create_task(read_all(c, url, 100, stream)), asyncio.create_task(read_all(c, url, 100, stream, slow=True)); done, rest = await asyncio.wait({a, b}, return_when=asyncio.FIRST_COMPLETED)
    for t in rest: t.cancel()
    await asyncio.sleep(3); return F.STATS["tokens"]
async def main():
    url = F.start(8795)
    async with httpx.AsyncClient(timeout=30) as c:
        F.reset(ms=200, token_ms=20); n = await customer_leaves(c, url, True); print(f"task cancelled after 1 s:     the service wrote {n:3} of 200 pieces")
        F.reset(ms=200, token_ms=20); n = await customer_leaves(c, url, False); print(f"task forgotten after 1 s:     the service wrote {n:3} of 200 pieces")
        F.reset(ms=100, token_ms=10); n = await race(c, url, False); print(f"\ntwo at once, first wins, one answer of 100 pieces at a time: {n} pieces written (the cancelled one is finished by the service anyway)")
        F.reset(ms=100, token_ms=10); n = await race(c, url, True); print(f"the same, streamed:                                          {n} pieces written (a closed line stops it)")
asyncio.run(main())
