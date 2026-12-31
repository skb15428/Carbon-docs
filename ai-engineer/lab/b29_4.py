# Purpose: cancelling: a user closes the page after 5 pieces. Stopping the read lets the server stop generating; carrying on reading pays for every piece. A timeout cuts a slow call short; finally blocks still run on cancel; and a bare except that swallows the cancel keeps a task alive that should have stopped.
import asyncio, time
import httpx
from slowmodel import Model
M = Model(piece_ms=20, pieces=200); URL = M.start(8734)
async def read(c, stop_after, cancel):
    shown = 0
    async with c.stream("POST", f"{URL}/stream", json={"q": "describe every sofa"}) as r:
        async for line in r.aiter_lines():
            if line.startswith("data: piece"):
                shown += 1
                if shown == stop_after and cancel: return shown               # leaving the block closes the connection
    return shown
async def page_closed(cancel):
    async with httpx.AsyncClient() as c:
        M.reset(); await read(c, 5, cancel); await asyncio.sleep(.3)
        return M.generated, M.abandoned
for cancel in (False, True):
    gen, ab = asyncio.run(page_closed(cancel))
    print(f"user leaves after 5 pieces, {'the read is stopped ' if cancel else 'reading carries on'}: the model generated {gen:3} pieces (stream abandoned: {bool(ab)})")

async def slow_call():
    async with httpx.AsyncClient() as c:
        t0 = time.perf_counter()
        try:
            async with asyncio.timeout(.5): await c.post(f"{URL}/chat", json={"q": "q", "ms": 3000})
        except TimeoutError: return time.perf_counter() - t0
print(f"\na 3-second call inside asyncio.timeout(0.5): gave up after {asyncio.run(slow_call()):.2f} s")

log = []
async def worker(swallow):
    for i in range(10):
        try: await asyncio.sleep(.1)
        except BaseException:                                                  # a bare except: also catches the cancel
            if not swallow: raise
            log.append("cancel swallowed")
        finally:
            if i == 0: log.append("finally ran")
    log.append("worker finished all 10 steps")
async def cancel_it(swallow):
    log.clear(); t = asyncio.create_task(worker(swallow)); await asyncio.sleep(.05); t.cancel()
    try: await t
    except asyncio.CancelledError: log.append("worker cancelled")
    return list(log)
print(f"cancel a worker that re-raises:   {asyncio.run(cancel_it(False))}")
print(f"cancel a worker that swallows it: {asyncio.run(cancel_it(True))}")
