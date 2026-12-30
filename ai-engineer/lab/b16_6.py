# Purpose: solution to the exercise: two lanes. Questions from people (wait at most 2 ms) and a bulk job of 2,000 texts (wait up to 50 ms, batches of 64). People's questions go first into every batch, so they never wait behind a full bulk batch for long.
import asyncio, random, time, numpy as np
from b16_1 import Batcher, TEXTS, embed_batch
class Lanes(Batcher):
    def __init__(s, fn, size=32): super().__init__(fn, size, 0); s.fast, s.bulk = asyncio.Queue(), asyncio.Queue()
    async def submit(s, x, fast=True): f = asyncio.get_running_loop().create_future(); await (s.fast if fast else s.bulk).put((x, f)); return await f
    async def run(s):
        loop = asyncio.get_running_loop()
        while True:
            if s.fast.empty() and s.bulk.empty(): await asyncio.sleep(.001); continue
            if not s.fast.empty(): await asyncio.sleep(.002)          # a person: wait at most 2 ms for company
            batch = []
            while len(batch) < s.size and not s.fast.empty(): batch.append(s.fast.get_nowait())
            while len(batch) < s.size and not s.bulk.empty(): batch.append(s.bulk.get_nowait())          # fill the rest with bulk
            out = await loop.run_in_executor(s.gpu, s.fn, [x for x, _ in batch])
            for (_, f), y in zip(batch, out): f.set_result(y)
async def scenario(b, two_lanes):
    w = asyncio.create_task(b.run()); bulk = [asyncio.create_task(b.submit(f"bulk text {i}", False) if two_lanes else b.submit(f"bulk text {i}")) for i in range(2000)]; await asyncio.sleep(.05); lat = []; r = random.Random(0)
    for x in TEXTS[:60]: t = time.perf_counter(); await b.submit(x); lat.append(time.perf_counter() - t); await asyncio.sleep(r.expovariate(20))
    await asyncio.gather(*bulk); w.cancel(); return np.percentile(lat, 50) * 1000, np.percentile(lat, 99) * 1000
async def main():
    a = await scenario(Batcher(embed_batch, 32, .02), False); b = await scenario(Lanes(embed_batch, 32), True)
    print(f"people's questions while 2,000 bulk texts are being embedded:\n   one queue:  median {a[0]:5.0f} ms, 99% {a[1]:5.0f} ms\n   two lanes:  median {b[0]:5.0f} ms, 99% {b[1]:5.0f} ms"); assert b[1] < a[1] / 5; print("everything right")
asyncio.run(main())
