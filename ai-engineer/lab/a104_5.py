# Purpose: the exercise: a stopwatch for any streaming service. Sends questions at fixed times (whether or not the earlier ones are finished), measures first token, time per token, total, and reports throughput, goodput and the slowest 5%. Tested with a server whose times we know exactly.
import asyncio, random, time
async def one(ask, q, start, at):
    await asyncio.sleep(max(0, start + at - time.perf_counter())); t0 = start + at; first = last = None; n = 0          # t0 is when it SHOULD have started: whoever starts late has waited
    try:
        async for _ in ask(q): last = time.perf_counter(); first = first or last; n += 1
    except Exception as e: return dict(error=type(e).__name__)
    return dict(first=first - t0, per=(last - first) / max(1, n - 1), total=last - t0, tokens=n) if n else dict(error="empty")
async def load(ask, questions, rate, limits=(1., .05), seed=0):
    r = random.Random(seed); at, T = 0., []; [T.append(at := at + r.expovariate(rate)) for _ in questions]; s = time.perf_counter(); R = await asyncio.gather(*[one(ask, q, s, a) for q, a in zip(questions, T)]); sec = time.perf_counter() - s
    ok = [x for x in R if "error" not in x]; q = lambda k, p: sorted(x[k] for x in ok)[min(len(ok) - 1, int(p * len(ok)))]; good = [x for x in ok if x["first"] <= limits[0] and x["per"] <= limits[1]]
    out = dict(n=len(R), errors=len(R) - len(ok), first=q("first", .5), first95=q("first", .95), per=q("per", .5), per95=q("per", .95), total95=q("total", .95), throughput=sum(x["tokens"] for x in ok) / sec, goodput=sum(x["tokens"] for x in good) / sec); print("  " + ", ".join(f"{k} {v:.3g}" for k, v in out.items())); return out
def server(first=.05, per=.005, places=10 ** 9, fail=()):          # a server with known times and a limited number of places
    sem = asyncio.Semaphore(places)
    async def ask(q):
        async with sem:
            if q in fail: raise ConnectionError()
            await asyncio.sleep(first)
            for i in range(20):
                if i: await asyncio.sleep(per)
                yield "x"
    return ask
async def main():
    print("enough places:"); a = await load(server(), range(60), 60); assert .045 < a["first"] < .08 and .004 < a["per"] < .012 and a["errors"] == 0
    print("only 4 places: the queue has to be visible in the first token"); b = await load(server(places=4), range(60), 60, limits=(.2, .05)); assert b["first95"] > 4 * a["first95"] and b["goodput"] < .8 * b["throughput"]
    print("two failures:"); c = await load(server(fail={3, 7}), range(20), 60); assert c["errors"] == 2
if __name__ == "__main__": asyncio.run(main())
