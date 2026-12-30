# Purpose: step 2: one worker for the model. Why not four threads that each run batches? And why the model must not run on the event loop itself: a heartbeat every 10 ms shows how long everything else is blocked.
import asyncio, concurrent.futures, time, numpy as np
from b16_1 import TEXTS, Batcher, embed_batch
async def heartbeat(stop, gaps):
    last = time.perf_counter()
    while not stop.is_set(): await asyncio.sleep(.01); now = time.perf_counter(); gaps.append(now - last - .01); last = now
async def workers(n):          # n workers, each with its own thread, taking batches from one queue
    b = Batcher(embed_batch); b.gpu = concurrent.futures.ThreadPoolExecutor(n); ws = [asyncio.create_task(b.run()) for _ in range(n)]
    t = time.perf_counter(); await asyncio.gather(*(b.submit(x) for x in TEXTS[:320])); t = time.perf_counter() - t; [w.cancel() for w in ws]; return 320 / t
async def on_loop(blocking):
    stop, gaps = asyncio.Event(), []; h = asyncio.create_task(heartbeat(stop, gaps)); await asyncio.sleep(.05)
    for i in range(0, 160, 16):
        if blocking: embed_batch(TEXTS[i:i + 16])          # the model right on the event loop
        else: await asyncio.get_running_loop().run_in_executor(None, embed_batch, TEXTS[i:i + 16])
        await asyncio.sleep(0)
    stop.set(); await h; return max(gaps) * 1000, np.mean(gaps) * 1000
async def main():
    for n in (1, 2, 4): print(f"{n} worker{'s' if n > 1 else ' '} taking batches from one queue: {await workers(n):5.0f} texts a second")
    for blocking in (True, False): m, a = await on_loop(blocking); print(f"\nmodel {'on the event loop  ' if blocking else 'in its own thread  '}: a heartbeat every 10 ms arrives up to {m:5.0f} ms late (on average {a:.1f} ms)")
asyncio.run(main())
