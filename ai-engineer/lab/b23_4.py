# Purpose: a canary release: the new version gets 5% of users, then 25%, 50%, 100%, while its errors and slowest answers are compared with the old one at each stage; worse means roll back. Two real local servers, a good new version and a bad one.
import asyncio, random, threading, time, zlib, numpy as np, uvicorn
import httpx
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

def version(name, fail, slow, seed):
    r = random.Random(seed)
    async def chat(req):
        await asyncio.sleep(r.lognormvariate(0, .3) * .08 * slow)
        if r.random() < fail: return JSONResponse({"error": "internal"}, 500)
        return JSONResponse({"version": name})
    return Starlette(routes=[Route("/chat", chat, methods=["POST"])])
def serve(app, port):
    s = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error", lifespan="off")); threading.Thread(target=s.run, daemon=True).start()
    while not s.started: time.sleep(.02)
    return f"http://127.0.0.1:{port}/chat"
OLD = serve(version("v1", .002, 1.0, 1), 8051)
NEW = {"good v2": serve(version("v2", .002, 1.0, 2), 8052), "bad v2": serve(version("v2", .03, 1.4, 3), 8053)}
def side(user, weight): return "new" if zlib.crc32(user.encode()) % 100 < weight else "old"      # the same user always lands on the same side

async def stage(new_url, weight, n=600, seed=0):
    r = random.Random(seed); res = {"old": [], "new": []}
    async with httpx.AsyncClient(timeout=10) as c:
        async def one(i):
            u = f"user{r.randrange(5000)}"; s = side(u, weight); t = time.perf_counter()
            resp = await c.post(new_url if s == "new" else OLD, json={"q": "hi"}); res[s].append((resp.status_code != 200, time.perf_counter() - t))
        sem = asyncio.Semaphore(20)
        async def limited(i):
            async with sem: await one(i)
        await asyncio.gather(*[limited(i) for i in range(n)])
    return res
def verdict(res):
    o, n = np.array(res["old"]), np.array(res["new"])
    if len(n) < 30: return "too few", 0, 0, 0, 0
    eo, en = o[:, 0].mean(), n[:, 0].mean(); po, pn = np.percentile(o[:, 1], 95), np.percentile(n[:, 1], 95)
    worse = en > eo + .01 or pn > po * 1.25                                                     # one point more errors, or a quarter slower at the tail
    return ("ROLL BACK" if worse else "go on"), eo, en, po * 1000, pn * 1000
for name, url in NEW.items():
    print(f"\n{name}:   stage | requests to new | errors old / new | slowest 5% old / new | decision")
    hurt = 0
    for k, w in enumerate((5, 25, 50, 100)):
        res, b = {"old": [], "new": []}, 0
        while True:                                                                             # stay at this share until the new side has 150 requests
            more = asyncio.run(stage(url, w, seed=10 * k + b)); b += 1; res = {s_: res[s_] + more[s_] for s_ in res}
            if len(res["new"]) >= 150 or w == 100: break
        v, eo, en, po, pn = verdict(res) if w < 100 else ("done", 0, 0, 0, 0)
        hurt += int(np.array(res["new"])[:, 0].sum()) if res["new"] else 0
        line = f"{eo:5.1%} / {en:5.1%}   | {po:5.0f} / {pn:5.0f} ms     " if w < 100 else f"{'':16}   | {'':20}"
        print(f"{'':10}{w:4}%  | {len(res['new']):8}        | {line}| {v}")
        if v == "ROLL BACK": break
    print(f"          errors seen by users of the new version: {hurt}")
