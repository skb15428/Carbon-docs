# Purpose: a time account as an exercise: run steps one after the other, compulsory and optional ones. Optional ones only if there's time, and they're called off when it's used up; the result says what was left out. Plus: a second call if the first is slow, and the loser is called off.
import asyncio, time
async def within(total, steps, reserve):          # steps: (name, function(state) → coroutine, "must" or "may"); reserve: seconds that the compulsory steps after it need, by name
    end, state, left_out = time.perf_counter() + total, {}, []
    for i, (name, f, kind) in enumerate(steps):
        need = sum(reserve.get(n, 0) for n, _, k in steps[i + 1:] if k == "must"); free = end - time.perf_counter() - need
        if kind == "may" and free <= reserve.get(name, 0): left_out.append(name); continue
        try: state[name] = await asyncio.wait_for(f(state), free if kind == "may" else max(.01, end - time.perf_counter() + 1.))
        except asyncio.TimeoutError:
            if kind == "must": raise
            left_out.append(name)
    return state, left_out
async def second_try(f, after):
    a = asyncio.create_task(f(1)); done, _ = await asyncio.wait({a}, timeout=after)
    if done: return a.result(), 1
    b = asyncio.create_task(f(2)); done, rest = await asyncio.wait({a, b}, return_when=asyncio.FIRST_COMPLETED); [t.cancel() for t in rest]; await asyncio.gather(*rest, return_exceptions=True); return done.pop().result(), 2
if __name__ == "__main__":
    def s(sec, v): return lambda st: _s(sec, v)
    async def _s(sec, v): await asyncio.sleep(sec); return v
    async def main():
        R = dict(check=.02, rewrite=.05, search=.03, rerank=.02, model=.10)
        st, out = await within(.4, [("check", s(.02, 1), "must"), ("rewrite", s(.06, 1), "may"), ("search", s(.03, 1), "must"), ("rerank", s(.02, 1), "may"), ("model", s(.1, "answer"), "must")], R); assert st["model"] == "answer" and out == []; print("everything's quick: nothing left out")
        t = time.perf_counter(); st, out = await within(.4, [("check", s(.02, 1), "must"), ("rewrite", s(5, 1), "may"), ("search", s(.03, 1), "must"), ("rerank", s(.02, 1), "may"), ("model", s(.1, "answer"), "must")], R); d = time.perf_counter() - t; assert st["model"] == "answer" and "rewrite" in out and d < .5; print(f"rewriting hangs: called off, answer after {d:.2f} s, left out: {out}")
        live = []
        async def call(i):
            live.append(i)
            try: await asyncio.sleep(1. if i == 1 else .05); return f"call {i}"
            finally: live.remove(i)
        assert await second_try(call, .08) == ("call 2", 2) and live == []; print("first call hangs: the second one wins, and nobody goes on running in the background")
        async def quick(i): await asyncio.sleep(.02); return f"call {i}"
        assert await second_try(quick, .08) == ("call 1", 1); print("first call is quick: no second one")
    asyncio.run(main())
