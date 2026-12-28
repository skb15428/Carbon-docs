# Purpose: which steps have to wait for each other? The same assistant one after the other, side by side, and with the safety check running next to the answer. Really run, with asyncio, waiting times shortened to a tenth.
import asyncio, time
S = .1
async def step(name, sec, log, value=None): t = time.perf_counter(); await asyncio.sleep(sec * S); log.append((name, t, time.perf_counter())); return value
async def one_by_one(log):
    if not await step("check", .25, log, True): return "refused"
    for n, s in (("profile", .15), ("orders", .30), ("help pages", .20), ("rerank", .12)): await step(n, s, log)
    await step("first token", .55, log); return "answer"
async def side_by_side(log):
    if not await step("check", .25, log, True): return "refused"
    async def pages(): await step("help pages", .20, log); await step("rerank", .12, log)
    await asyncio.gather(step("profile", .15, log), step("orders", .30, log), pages()); await step("first token", .55, log); return "answer"
async def at_the_same_time(log, ok=True):          # the check runs next to it; nothing is shown before it's through
    check = asyncio.create_task(step("check", .25, log, ok))
    async def rest():
        async def pages(): await step("help pages", .20, log); await step("rerank", .12, log)
        await asyncio.gather(step("profile", .15, log), step("orders", .30, log), pages()); await step("first token", .55, log); return "answer"
    work = asyncio.create_task(rest())
    if not await check: work.cancel(); return "refused, the rest called off"
    return await work
if __name__ == "__main__":
    async def main():
        print("way                          | until the first word")
        for n, f in (("one after the other", one_by_one), ("searches side by side", side_by_side), ("the check next to it as well", at_the_same_time)): log = []; t = time.perf_counter(); out = await f(log); print(f"{n:28} | {(time.perf_counter() - t) / S:.2f} s   {out}")
        log = []; t = time.perf_counter(); out = await at_the_same_time(log, False); await asyncio.sleep(.1); print(f"{'and if the check says no':28} | {(time.perf_counter() - t - .1) / S:.2f} s   {out}; finished until then: {', '.join(n for n, *_ in log)}")
    asyncio.run(main())
