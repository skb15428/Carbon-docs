# Purpose: gather, semaphores and task groups: 200 questions to a model that refuses more than 10 at once. Firing all at once gets refusals; a semaphore of 10 gets none. Then one question fails: a TaskGroup cancels the rest, plain gather leaves them running unseen, and return_exceptions waits for all of them.
import asyncio, time
import httpx
from slowmodel import Model
M = Model(ms=100, limit=10); URL = M.start(8732)
FIN = {"n": 0}
async def ask(c, q, **kw):
    r = await c.post(f"{URL}/chat", json={"q": q, **kw})
    if r.status_code != 200: raise RuntimeError(f"{r.status_code} {r.json()['error']}")
    FIN["n"] += 1; return r.json()["answer"]                                   # counts answers that reached our code
async def all_at_once(n=200):
    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=None)) as c:
        res = await asyncio.gather(*(ask(c, f"q{i}") for i in range(n)), return_exceptions=True)
    return sum(isinstance(r, Exception) for r in res)
async def with_semaphore(n=200, k=10):
    sem = asyncio.Semaphore(k)
    async def limited(c, q):
        async with sem: return await ask(c, q)                                 # at most k inside at once
    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=None)) as c:
        res = await asyncio.gather(*(limited(c, f"q{i}") for i in range(n)), return_exceptions=True)
    return sum(isinstance(r, Exception) for r in res)
for name, f in (("all 200 at once", all_at_once), ("semaphore of 10", with_semaphore)):
    M.reset(); t0 = time.perf_counter(); bad = asyncio.run(f())
    print(f"{name:16}: {bad:3} refused (429), {M.done:3} answered, at most {M.peak} at once at the server, {time.perf_counter() - t0:.2f} s")

async def one_fails(how):
    async with httpx.AsyncClient() as c:
        jobs = [ask(c, f"q{i}", ms=1000) for i in range(9)] + [ask(c, "bad", ms=50, fail=True)]
        t0 = time.perf_counter(); FIN["n"] = 0
        try:
            if how == "TaskGroup":
                async with asyncio.TaskGroup() as tg: [tg.create_task(j) for j in jobs]
            elif how == "gather": await asyncio.gather(*jobs)
            else: res = await asyncio.gather(*jobs, return_exceptions=True); out = f"returned {sum(isinstance(r, Exception) for r in res)} error, {sum(isinstance(r, str) for r in res)} answers"
        except* RuntimeError: out = "raised the error"
        t = time.perf_counter() - t0; seen = FIN["n"]; await asyncio.sleep(1.2)   # wait: are the others still working?
        return out, t, FIN["n"] - seen
print("\nnine 1-second questions and one that fails after 0.05 s:")
for how in ("TaskGroup", "gather", "gather(return_exceptions=True)"):
    M.reset(limit=1000); out, t, later = asyncio.run(one_fails(how))
    print(f"  {how:30} {out:28} after {t:4.2f} s; afterwards {later} of the other 9 still ran to the end in our code, {M.done} at the server")
