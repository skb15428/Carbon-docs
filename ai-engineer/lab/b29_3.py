# Purpose: streams: read a model’s answer piece by piece as it is written (first piece in 0.2 s instead of the whole answer in 1 s), read five streams at once, and pass pieces from a fast model to a slow reader through a bounded queue so memory can’t run away.
import asyncio, time
import httpx
from slowmodel import Model
M = Model(piece_ms=20, pieces=40); URL = M.start(8733)
async def stream(c, q, on_piece=None):
    t0, first, pieces = time.perf_counter(), None, 0
    async with c.stream("POST", f"{URL}/stream", json={"q": q}) as r:
        async for line in r.aiter_lines():
            if not line.startswith("data: ") or line == "data: [DONE]": continue
            pieces += 1; first = first or time.perf_counter() - t0
            if on_piece: await on_piece(line[6:])
    return first, time.perf_counter() - t0, pieces
async def main():
    async with httpx.AsyncClient() as c:
        first, total, n = await stream(c, "When will my sofa arrive?")
        print(f"one stream: first piece after {first:.2f} s, all {n} pieces after {total:.2f} s; without streaming the reader waits the full {total:.2f} s")
        t0 = time.perf_counter(); res = await asyncio.gather(*(stream(c, f"q{i}") for i in range(5)))
        print(f"five streams at once: all done in {time.perf_counter() - t0:.2f} s, first pieces after {min(r[0] for r in res):.2f}–{max(r[0] for r in res):.2f} s")
        for size in (0, 5):                                                    # 0 = no limit
            q, high = asyncio.Queue(maxsize=size), [0]
            async def put(piece): await q.put(piece); high[0] = max(high[0], q.qsize())   # waits when the queue is full
            async def reader():                                                # a slow phone: 60 ms per piece
                while (p := await q.get()) is not None: await asyncio.sleep(.06)
            t0 = time.perf_counter(); task = asyncio.create_task(reader())
            await stream(c, "q", on_piece=put); await q.put(None); await task
            print(f"queue {'without a limit' if size == 0 else f'of at most {size}':17}: up to {high[0]:2} pieces waiting in memory, reader done after {time.perf_counter() - t0:.2f} s")
asyncio.run(main())
print(f"the model generated {M.generated} pieces in all; with a limit, the stream simply slows to the reader’s pace")
