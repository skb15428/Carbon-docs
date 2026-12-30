# Purpose: step 1: the batcher. Requests wait in a queue; the worker takes the first, then waits a little (at most 10 ms) for more, at most 16; then the model does them all at once. Here with the small embedding model on the processor.
import asyncio, concurrent.futures, random, time, numpy as np
import lab
def embed_batch(texts):          # the model: one call for many texts (no disk cache here: we want the real time)
    s, t, names = lab._onnx("bge"); e = t.encode_batch(list(texts)); f = {"input_ids": [x.ids for x in e], "attention_mask": [x.attention_mask for x in e], "token_type_ids": [x.type_ids for x in e]}; L = max(len(x) for x in f["input_ids"])
    f = {k: np.array([r + [0] * (L - len(r)) for r in v], dtype=np.int64) for k, v in f.items() if k in names}; h = s.run(None, f)[0][:, 0]; return h / np.linalg.norm(h, axis=1, keepdims=True)
class Batcher:
    def __init__(s, fn, size=16, wait=.010):
        s.fn, s.size, s.wait, s.q, s.sizes = fn, size, wait, asyncio.Queue(), []; s.gpu = concurrent.futures.ThreadPoolExecutor(1)          # one worker owns the model, like one GPU
    async def submit(s, x): f = asyncio.get_running_loop().create_future(); await s.q.put((x, f)); return await f
    async def run(s):
        loop = asyncio.get_running_loop()
        while True:
            batch = [await s.q.get()]; end = loop.time() + s.wait
            while len(batch) < s.size and (left := end - loop.time()) > 0:
                try: batch.append(await asyncio.wait_for(s.q.get(), left))
                except asyncio.TimeoutError: break
            s.sizes.append(len(batch)); out = await loop.run_in_executor(s.gpu, s.fn, [x for x, _ in batch])          # the event loop stays free while the model works
            for (_, f), y in zip(batch, out): f.set_result(y)
TEXTS = [f"How long can I return a {random.Random(i).choice(['mixer', 'kettle', 'frying pan', 'air fryer', 'toaster'])} bought on day {i}?" for i in range(400)]
async def load(b, rate, n=400, seed=0):          # requests arrive at random, on average `rate` per second
    r = random.Random(seed); lat = []; w = asyncio.create_task(b.run())
    async def one(x): t = time.perf_counter(); await b.submit(x); lat.append(time.perf_counter() - t)
    t0 = time.perf_counter(); tasks = []
    for x in TEXTS[:n]: tasks.append(asyncio.create_task(one(x))); await asyncio.sleep(r.expovariate(rate))
    await asyncio.gather(*tasks); w.cancel(); return n / (time.perf_counter() - t0), lat
if __name__ == "__main__":
    embed_batch(TEXTS[:8]); t = time.perf_counter(); [embed_batch([x]) for x in TEXTS[:64]]; one = (time.perf_counter() - t) / 64; t = time.perf_counter(); embed_batch(TEXTS[:64]); many = (time.perf_counter() - t) / 64; print(f"the model alone: one text at a time {one * 1000:.1f} ms each, 64 together {many * 1000:.1f} ms each ({one / many:.1f} × as fast)")
    async def main():
        b = Batcher(embed_batch); thr, lat = await load(b, 100); c = np.bincount(b.sizes); print(f"\n400 requests arriving at about 100 a second, batches of at most 16, waiting at most 10 ms:\n   batches formed: {len(b.sizes)}, sizes {', '.join(f'{k}: {v}×' for k, v in enumerate(c) if v)}")
    asyncio.run(main())
