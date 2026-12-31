# Purpose: common deadlocks in async code, each caught by a timeout and then fixed: taking the same lock twice, nested calls that each need a slot from the same semaphore, a producer filling a bounded queue before any reader starts, two tasks each waiting for the other, and blocking the event loop on a result only that loop can produce.
import asyncio, threading, time
async def guard(coro, s=1.0):
    t0 = time.perf_counter()
    try:
        async with asyncio.timeout(s): await coro
        return f"finished in {time.perf_counter() - t0:.2f} s"
    except TimeoutError: return f"stuck: gave up after {s:.0f} s"
# 1. the same lock twice: asyncio.Lock is not re-entrant
async def lock_twice(fixed):
    lock = asyncio.Lock()
    async def token():
        if fixed: return "tok"                                                 # fix: the caller already holds the lock
        async with lock: return "tok"
    async with lock: await asyncio.sleep(.01); await token()
# 2. nested calls share one semaphore: 2 agent runs hold both slots, their tool calls wait for a slot forever
async def nested(fixed):
    runs = asyncio.Semaphore(2); tools = asyncio.Semaphore(2) if fixed else runs   # fix: a separate limit per level
    async def tool():
        async with tools: await asyncio.sleep(.05)
    async def agent():
        async with runs: await asyncio.sleep(.01); await asyncio.gather(tool(), tool())
    await asyncio.gather(*(agent() for _ in range(4)))
# 3. a bounded queue filled before any reader exists
async def queue_first(fixed):
    q = asyncio.Queue(maxsize=5); got = []
    async def reader():
        while (x := await q.get()) is not None: got.append(x)
    if fixed: r = asyncio.create_task(reader())                                # fix: start the reader first
    for i in range(10): await q.put(i)
    if not fixed: r = asyncio.create_task(reader())
    await q.put(None); await r
# 4. two tasks, each waiting for the other to go first
async def circular(fixed):
    a_ready, b_ready = asyncio.Event(), asyncio.Event()
    async def a():
        if not fixed: await b_ready.wait()
        a_ready.set()
    async def b(): await a_ready.wait(); b_ready.set()
    await asyncio.gather(a(), b())
print(f"{'deadlock':44} {'as written':28} {'fixed'}")
for name, f in (("the same lock taken twice", lock_twice), ("nested calls, one shared semaphore", nested), ("bounded queue filled before the reader", queue_first), ("two tasks waiting for each other", circular)):
    print(f"{name:44} {asyncio.run(guard(f(False))):28} {asyncio.run(guard(f(True)))}")

def blocks_its_own_loop(fixed):                                               # 5. waiting, in the loop’s own thread, for the loop
    loop, out = asyncio.new_event_loop(), {}
    async def answer(): await asyncio.sleep(.05); return "answer"
    async def handler():
        if fixed: out["r"] = await answer()                                    # fix: await it
        else: out["r"] = asyncio.run_coroutine_threadsafe(answer(), loop).result()   # blocks the very thread that would run answer()
    th = threading.Thread(target=lambda: loop.run_until_complete(handler()), daemon=True); t0 = time.perf_counter(); th.start(); th.join(1.0)
    return "stuck: still blocked at 1 s" if th.is_alive() else f"finished in {time.perf_counter() - t0:.2f} s"
print(f"{'blocking the loop on its own future':44} {blocks_its_own_loop(False):28} {blocks_its_own_loop(True)}")
print("\nno error, no message: a deadlock just waits. Timeouts on every await that can wait for others turn a silent hang into an error you can see.")
