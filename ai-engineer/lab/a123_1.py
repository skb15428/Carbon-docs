# Purpose: when do you give up on an answer that arrives piece by piece? One limit for the whole thing, or three clocks: until the first piece, between two pieces, altogether. Tried out on five kinds of call, really run (times shortened to a fifth).
import asyncio, time, httpx
from gate import Broken, to, back
from provider import Provider
import json
B = dict(messages=[{"role": "user", "content": "x"}])
async def call(h, p, first, gap, total):          # returns (how it ended, pieces, seconds)
    t0 = time.perf_counter(); n = 0; path, head, body = to(p.kind, "m", B)
    try:
        async with asyncio.timeout(total):
            async with h.stream("POST", p.url + path, json=body, headers={head: "k"}, timeout=httpx.Timeout(5., read=None)) as r:
                it = r.aiter_lines()
                while True:
                    try: line = await asyncio.wait_for(anext(it), first if n == 0 else gap)
                    except StopAsyncIteration: return ("finished", n, time.perf_counter() - t0)
                    if line.startswith("data: ") and line != "data: [DONE]":
                        x = back(p.kind, json.loads(line[6:])); n += bool(x[0])
                        if x[1]: return ("finished", n, time.perf_counter() - t0)
    except (asyncio.TimeoutError, TimeoutError): return ("given up", n, time.perf_counter() - t0)
    except httpx.HTTPError: return ("broken off", n, time.perf_counter() - t0)
async def main():
    K = {"ordinary: 100 pieces": dict(n=100, per=.01), "long: 600 pieces": dict(n=600, per=.01), "never begins": dict(n=100, hang=20.), "stops after 40 pieces": dict(n=100, per=.01, stall=40), "line breaks after 40": dict(n=100, per=.01, cut=40)}; P = {}
    for k, v in K.items(): p = P[k] = Provider("openai", ttft=.1, per=v.get("per", .01), n=v["n"]); [setattr(p, a, v[a]) for a in ("hang", "stall", "cut") if a in v]
    async with httpx.AsyncClient() as h:
        print(f"{'kind of call':22} | one limit, 2 s in all  | one limit, 12 s in all | three clocks: first 0.8, gap 0.4, all 12")
        for k, p in P.items(): R = [await call(h, p, *c) for c in ((99, 99, 2.), (99, 99, 12.), (.8, .4, 12.))]; print(f"{k:22} | " + " | ".join(f"{e:10} {n:3} {s:4.1f} s " for e, n, s in R))
if __name__ == "__main__": asyncio.run(main())
