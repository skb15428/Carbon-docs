# Purpose: a provider goes down for four seconds in the middle of the traffic. What do the people notice? Four gateways: does nothing, tries again, switches to the second provider, and switches with a fuse that remembers it. Two kinds of failure: says “error” at once, or just hangs. Everything really runs on this computer.
import asyncio, time, httpx
from gate import Broken, call
from provider import Provider
B = dict(messages=[{"role": "user", "content": "How much does the kettle hold?"}], max_tokens=8)
class Fuse:          # after 5 mistakes in a row: 2 seconds long nobody goes there, then one tries it
    def __init__(s): s.bad, s.until = 0, 0.
    def open(s): return time.perf_counter() < s.until
    def ok(s): s.bad = 0
    def fail(s): s.bad += 1; s.until = time.perf_counter() + 2 if s.bad >= 5 else s.until
async def one(h, P, way, F):
    t = time.perf_counter(); plan = {"nothing": [0], "again": [0, 0, 0], "switch": [0, 1], "fuse": [0, 1]}[way]
    for k, i in enumerate(plan):
        if way == "fuse" and i == 0 and F.open(): continue
        if way == "again" and k: await asyncio.sleep(.1 * 2 ** k)
        try:
            n = 0; first = None
            async for text, end, use in call(h, P[i], "m", "k", B, timeout=1.): first = first or time.perf_counter() - t
            F.ok() if i == 0 else None; return first
        except Broken: F.fail() if i == 0 else None
    return None
async def play(way, kind):
    P = [Provider("openai", ttft=.05, per=.002, n=8), Provider("anthropic", ttft=.08, per=.002, n=8)]; F = Fuse(); out = []
    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=500)) as h:
        async def fault(): await asyncio.sleep(1); setattr(P[0], *(("down", True) if kind == "error" else ("hang", 20.))); await asyncio.sleep(4); P[0].down, P[0].hang = False, 0.
        jobs = [asyncio.create_task(fault())]
        for i in range(8 * 40): jobs.append(asyncio.create_task(one(h, P, way, F))); await asyncio.sleep(1 / 40)
        out = (await asyncio.gather(*jobs))[1:]
    g = sorted(x for x in out if x); return sum(x is None for x in out) / len(out), g[len(g) // 2] * 1000, g[int(len(g) * .95)] * 1000, len(P[0].seen)
if __name__ == "__main__":
    print("8 seconds, 40 questions per second, provider 1 is down for 4 of them")
    for kind, t in (("error", "it answers “503” at once"), ("hang", "it accepts everything and says nothing (time limit 1 s)")):
        print(f"\n{t}\nthe gateway …                 | without an answer | first piece: middle | slowest 5% | attempts at provider 1")
        for w, n in (("nothing", "passes it on"), ("again", "tries 3 times"), ("switch", "switches to provider 2"), ("fuse", "switches, with a fuse")): a = asyncio.run(play(w, kind)); print(f"{n:29} | {a[0]:17.0%} | {a[1]:16.0f} ms | {a[2]:7,.0f} ms | {a[3]}")
