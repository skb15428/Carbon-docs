# Purpose: mixing in blocking code: a heartbeat measures how late the event loop wakes up while five blocking calls (a synchronous SDK, a sleep) and four CPU-heavy jobs (counting words in pure Python) run straight in the loop, in threads with asyncio.to_thread, and in processes.
import asyncio, time
from concurrent.futures import ProcessPoolExecutor
def blocking_call(): time.sleep(.3); return "answer"                          # a synchronous client waiting on the network
def cpu_job(n=8_000_000):                                                     # pure Python work: holds the GIL
    s = 0
    for i in range(n): s += i % 7
    return s
async def heartbeat(stop, worst):
    while not stop.is_set():
        t0 = time.perf_counter(); await asyncio.sleep(.01); worst[0] = max(worst[0], time.perf_counter() - t0 - .01)
async def run(kind, how, pool):
    stop, worst = asyncio.Event(), [0.]; hb = asyncio.create_task(heartbeat(stop, worst)); await asyncio.sleep(.05)
    job, n = (blocking_call, 5) if kind == "blocking" else (cpu_job, 4)
    t0 = time.perf_counter()
    if how == "in the loop": [job() for _ in range(n)]
    elif how == "to_thread": await asyncio.gather(*(asyncio.to_thread(job) for _ in range(n)))
    else: loop = asyncio.get_running_loop(); await asyncio.gather(*(loop.run_in_executor(pool, job) for _ in range(n)))
    t = time.perf_counter() - t0; stop.set(); await hb
    return t, worst[0]
async def main():
    with ProcessPoolExecutor(2) as pool:
        await asyncio.get_running_loop().run_in_executor(pool, cpu_job, 10)    # start the workers before timing
        print(f"{'work':26} {'where':12} {'total':>7} {'loop late by, at worst':>23}")
        for kind, label in (("blocking", "5 blocking calls of 0.3 s"), ("cpu", "4 CPU jobs")):
            for how in ("in the loop", "to_thread", "processes"):
                if kind == "blocking" and how == "processes": continue
                t, w = await run(kind, how, pool); print(f"{label:26} {how:12} {t:6.2f} s {w * 1e3:20.0f} ms")
asyncio.run(main())
