# Purpose: one robust call as an exercise: three clocks, a second attempt only while nothing's been shown yet, then the stand-in, then the ladder; and a budget for attempts, so that an outage doesn't become an avalanche.
import asyncio, time
class Budget:          # at most `share` additional attempts, measured on the questions so far
    def __init__(s, share=.1, start=3): s.q, s.extra, s.share, s.start = 0, 0, share, start
    def question(s): s.q += 1
    def may(s): ok = s.extra < s.start + s.share * s.q; s.extra += ok; return ok
async def robust(models, show, budget, first=.1, gap=.05, total=1., kept=None):          # models: functions that return an asynchronous stream; show(text): what the person sees
    budget.question(); end = time.perf_counter() + total; n = 0
    for i, m in enumerate([models[0], *models]):          # main model, main model again, stand-ins
        if i and not budget.may(): break
        if i == 0 and len(models) == 0: break
        it = m().__aiter__()
        try:
            while True:
                left = end - time.perf_counter()
                if left <= 0: raise asyncio.TimeoutError
                try: w = await asyncio.wait_for(anext(it), min(left, first if n == 0 else gap))
                except StopAsyncIteration: return "answered" if i < 2 else "stand-in"
                show(w); n += 1
        except (asyncio.TimeoutError, TimeoutError, ConnectionError):
            await it.aclose()
            if n: show(" … (interrupted, please ask again)"); return "cut off"          # something's been shown already: don't begin again secretly with another text
    if kept: show(kept); return "kept"
    show("I can't answer at the moment. We've noted your question and will write to you."); return "sorry"
if __name__ == "__main__":
    calls = []
    def model(name, words=5, begin=.01, per=.005, stop=None, die=None):
        async def s():
            calls.append(name)
            await asyncio.sleep(begin)
            for k in range(words):
                if k == stop: await asyncio.sleep(9)
                if k == die: raise ConnectionError
                yield f"{name}{k} "; await asyncio.sleep(per)
        return s
    async def t(models, **k): out = []; calls.clear(); t0 = time.perf_counter(); r = await robust(models, out.append, k.pop("budget", Budget()), **k); return r, "".join(out), time.perf_counter() - t0
    async def main():
        r, x, _ = await t([model("a"), model("b")]); assert r == "answered" and calls == ["a"]; print("everything fine: one call")
        r, x, s = await t([model("a", begin=9), model("b")]); assert r == "stand-in" and x.startswith("b0") and calls == ["a", "a", "b"] and s < .4; print(f"main model hangs: stand-in after {s:.2f} s")
        r, x, _ = await t([model("a", stop=3), model("b")]); assert r == "cut off" and "b0" not in x and x.startswith("a0 a1 a2"); print("stops in the middle: says so, no second text mixed in")
        r, x, _ = await t([model("a", die=0), model("b", die=0)], kept="Yesterday's answer"); assert r == "kept"; r, x, _ = await t([model("a", die=0)]); assert r == "sorry" and "noted" in x; print("everything's down: kept answer, or an honest sentence")
        B = Budget(); n = 0
        for _ in range(100): await t([model("a", die=0), model("b", die=0)], budget=B); n += len(calls)
        assert n < 130; print(f"100 questions during an outage: {n} calls instead of 300")
        r, x, s = await t([model("a", words=10_000)]); assert r == "cut off" and s < 1.2; print("endless answer: over after the total time")
    asyncio.run(main())
