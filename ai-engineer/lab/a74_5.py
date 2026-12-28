# Purpose: fan out properly. Ten workers side by side, at most four at once, each with a time limit and one repeat; if one fails for good, the others' results still count. Without a model, so that you can test the pattern itself.
import asyncio, random, time
random.seed(3); PLAN = {f"part {i}": random.choice([.1, .15, .2, .25, .3]) for i in range(1, 11)}; PLAN["part 4"] = 5.0; fails = {"part 7": 1, "part 9": 99}                 # part 4 hangs, part 7 fails once, part 9 always
running = most = 0
async def worker(name):                                                       # stands for a call to a model
    global running, most
    running += 1; most = max(most, running)
    try:
        await asyncio.sleep(PLAN[name])
        if fails.get(name, 0) > 0: fails[name] -= 1; raise ConnectionError("503")
        return f"{name}: done"
    finally: running -= 1
async def careful(name, gate, limit=.5, tries=2):
    for n in range(tries):
        try:
            async with gate: return "ok", await asyncio.wait_for(worker(name), limit)
        except (TimeoutError, ConnectionError) as e: why = "too slow" if isinstance(e, TimeoutError) else str(e); await asyncio.sleep(.05 * 2 ** n)                                    # wait a little longer each time
    return "failed", f"{name}: {why}, {tries} tries"
async def main():
    gate = asyncio.Semaphore(4); t = time.time(); R = await asyncio.gather(*(careful(n, gate) for n in PLAN)); ok = [x for s, x in R if s == "ok"]; bad = [x for s, x in R if s != "ok"]
    print(f"{len(ok)} of {len(PLAN)} parts done, never more than {most} at once, {time.time() - t:.1f} s (one after the other, with waiting for the hanging one: {sum(PLAN.values()):.1f} s)"); print("missing:", bad)
    print("result:", "complete" if not bad else f"partial: say so in the answer (“{len(bad)} of {len(PLAN)} parts are missing”)" if len(ok) >= .7 * len(PLAN) else "give up")
asyncio.run(main())
