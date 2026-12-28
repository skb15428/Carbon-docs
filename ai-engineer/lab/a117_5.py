# Purpose: everything goes through the gateway, so it can take everything down. Three tests: the log database becomes slow, the budget database is gone, and how often is the whole thing down, depending on the number of copies?
import asyncio, time
class Store:          # a pretend database: slow or gone
    def __init__(s, delay=.002, gone=False): s.delay, s.gone, s.rows = delay, gone, []
    async def write(s, x): await asyncio.sleep(s.delay); s.rows.append(x)
    async def allowed(s, team):
        if s.gone: await asyncio.sleep(.2); raise ConnectionError
        await asyncio.sleep(s.delay); return True
async def model(): await asyncio.sleep(.05)
async def run(log_way, delay, n=400):
    DB = Store(delay); Q = asyncio.Queue(300); lost = [0]; T = []
    async def writer():
        while True: x = [await Q.get()]; [x.append(Q.get_nowait()) for _ in range(min(99, Q.qsize()))]; await DB.write(x)          # up to 100 lines in one go
    w = asyncio.create_task(writer())
    async def one(i):
        t = time.perf_counter(); await model()
        if log_way == "at once": await DB.write(i)
        else:
            try: Q.put_nowait(i)
            except asyncio.QueueFull: lost[0] += 1
        T.append(time.perf_counter() - t)
    jobs = []
    for i in range(n): jobs.append(asyncio.create_task(one(i))); await asyncio.sleep(.002)
    await asyncio.gather(*jobs); await asyncio.sleep(.05); w.cancel(); T.sort(); return T[len(T) // 2] * 1000, lost[0]
async def budget(way, n=200):
    DB = Store(gone=True); last = {"shop": True}; ok = 0; bad = [0]; T = []; until = [0.]
    async def one():
        nonlocal ok; t = time.perf_counter()
        try:
            if way == "remembers" and time.perf_counter() < until[0]: raise ConnectionError
            a = await DB.allowed("shop")
        except ConnectionError: until[0] = time.perf_counter() + 1; a = {"stops": False, "goes on": True, "remembers": last["shop"]}[way]
        if a: await model(); ok += 1
        T.append(time.perf_counter() - t)
    for _ in range(10): await asyncio.gather(*[one() for _ in range(n // 10)])
    T.sort(); return ok / n, T[len(T) // 2] * 1000
async def main():
    print("time per question, model alone 50 ms\nthe log database …         | wait until it's written | into a queue, written in the background")
    for d, n in ((.002, "is all right (2 ms)"), (.4, "is slow (400 ms)")): a, b = await run("at once", d), await run("queue", d); print(f"{n:26} | {a[0]:20.0f} ms | {b[0]:.0f} ms, lines lost: {b[1]}")
    print("\nthe budget database is gone\nthe gateway …                            | questions answered | time")
    for w, n in (("stops", "stops everything"), ("goes on", "lets everybody through, but asks each time"), ("remembers", "takes the last known state for a while")): a = await budget(w); print(f"{n:42} | {a[0]:16.0%} | {a[1]:.0f} ms")
    print("\navailability: gateway × best of two providers (99.5% each)")
    for g, n in ((.995, "one gateway, 99.5%"), (1 - .005 ** 2, "two copies, 99.5% each"), (1 - .005 ** 3, "three copies")): p = 1 - .005 ** 2; print(f"  {n:24} {g * p:.4%} → {(1 - g * p) * 43200:.0f} minutes a month down (one provider directly: {.005 * 43200:.0f})")
if __name__ == "__main__": asyncio.run(main())
