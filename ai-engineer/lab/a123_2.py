# Purpose: how many times do you pay for one answer? The provider takes a little longer than the time limit, and three layers of the program each try three times. Everything the provider writes is billed, even if nobody's listening any more. Counted on a real pretend provider.
import asyncio, httpx
from fastapi import FastAPI, Request
from provider import serve
class Slow:          # writes 50 tokens in 0.5 seconds, bills them, and knows the numbers of the requests
    def __init__(s, sec=.5, stops=True): s.sec, s.stops, s.billed, s.calls, s.done, s.app = sec, stops, 0, 0, {}, FastAPI(); s.app.post("/ask")(s.ask); s.url = serve(s.app)
    async def ask(s, req: Request):
        k = req.headers.get("idempotency-key"); s.calls += 1
        if k in s.done: return {"text": await s.done[k]}          # the same number again: wait for the answer that's already being written
        async def write():
            for _ in range(50): await asyncio.sleep(s.sec / 50); s.billed += 1
            return "answer"
        job = asyncio.create_task(write())
        if k: s.done[k] = job
        return {"text": await asyncio.shield(job)}
async def once(h, url, limit, key=None):
    try: return (await h.post(url + "/ask", json={}, headers={"Idempotency-Key": key} if key else {}, timeout=limit)).json()["text"]
    except httpx.HTTPError: return None
async def layers(f, depth, tries=3):          # each layer repeats the one below it
    for _ in range(tries):
        r = await (f() if depth == 1 else layers(f, depth - 1, tries))
        if r: return r
async def main():
    print("answer: 50 tokens in 0.5 s, time limit 0.4 s\nway                                              | calls | tokens billed | answer?")
    async with httpx.AsyncClient() as h:
        for n, d, lim, key in (("1 layer, 3 attempts", 1, .4, None), ("3 layers with 3 attempts each", 3, .4, None), ("1 layer, 3 attempts, the same request number", 1, .4, "req-812"), ("no attempts, but a limit that fits (1 s)", 0, 1., None)):
            P = Slow(); r = await (layers(lambda: once(h, P.url, lim, key), d) if d else once(h, P.url, lim)); await asyncio.sleep(.6); print(f"{n:48} | {P.calls:5} | {P.billed:13,} | {'yes' if r else 'no'}")
    import numpy as np; r = np.random.default_rng(0); print("\na provider refuses 60% for a minute, 1,000 questions; attempts that go to it")
    for n, budget in (("each up to 3 times again", None), ("again only for 10% of the questions altogether", .1)):
        calls = extra = lost = 0
        for i in range(1000):
            k = 0
            while True:
                calls += 1; ok = r.random() > .6
                if ok or k == 3 or (budget is not None and extra >= budget * (i + 1)): break
                k += 1; extra += 1
            lost += not ok
        print(f"  {n:46} | {calls:,} calls | {lost} without an answer")
if __name__ == "__main__": asyncio.run(main())
