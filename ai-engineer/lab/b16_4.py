# Purpose: step 4: one bad request in a batch. A text the model can't take makes the whole batch fail, and fifteen innocent callers get an error. Remedy: check before queueing, and if a batch fails anyway, split it and try the halves.
import asyncio, numpy as np
from b16_1 import Batcher, TEXTS, embed_batch
CALLS = []
def picky(texts):          # a model that fails on one kind of input (here: an empty text)
    CALLS.append(len(texts))
    if any(not t.strip() for t in texts): raise ValueError("empty text in the batch")
    return embed_batch(texts)
class Safe(Batcher):
    async def run(s):
        loop = asyncio.get_running_loop()
        while True:
            batch = [await s.q.get()]; end = loop.time() + s.wait
            while len(batch) < s.size and (left := end - loop.time()) > 0:
                try: batch.append(await asyncio.wait_for(s.q.get(), left))
                except asyncio.TimeoutError: break
            await s.do(batch)
    async def do(s, batch):
        try: out = await asyncio.get_running_loop().run_in_executor(s.gpu, s.fn, [x for x, _ in batch])
        except Exception as e:
            if len(batch) == 1: batch[0][1].set_exception(e); return          # only the bad one fails
            h = len(batch) // 2; await s.do(batch[:h]); await s.do(batch[h:]); return
        for (_, f), y in zip(batch, out): f.set_result(y)
async def run(cls, texts):
    CALLS.clear(); b = cls(picky, size=16, wait=.02); w = asyncio.create_task(b.run()); r = await asyncio.gather(*(b.submit(x) for x in texts), return_exceptions=True); w.cancel(); return sum(isinstance(x, Exception) for x in r), len(CALLS)
class Plain(Safe):
    async def do(s, batch):
        try: out = await asyncio.get_running_loop().run_in_executor(s.gpu, s.fn, [x for x, _ in batch])
        except Exception as e: [f.set_exception(e) for _, f in batch]; return          # everyone in the batch gets the error
        for (_, f), y in zip(batch, out): f.set_result(y)
async def main():
    T = TEXTS[:160]; T[37] = "   "          # one bad request among 160
    for name, cls in (("whole batch fails", Plain), ("split and try the halves", Safe)): e, c = await run(cls, T); print(f"{name:26} callers with an error: {e:3} of 160   model calls: {c}")
    ok = [t for t in T if t.strip()]; print(f"checked before queueing: the empty one is refused at once; the other {len(ok)} never meet it")
asyncio.run(main())
