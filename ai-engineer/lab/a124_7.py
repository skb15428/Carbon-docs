# Purpose: Asha closes the tab in the middle of an answer. Three ways to deal with it, really run: notice nothing, break off, or go on writing and keep it for her. What does the model write, what's saved, what does she see when she comes back?
import asyncio, httpx
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from provider import serve
S = dict(written=0, saved={}); app = FastAPI()
async def model(n=100):
    for i in range(n): await asyncio.sleep(.004); S["written"] += 1; yield f"w{i} "
@app.get("/ignore")
async def ignore():
    q = asyncio.Queue()
    async def job(): [await q.put(x) async for x in model()]; await q.put(None)          # writes into a queue that nobody empties any more
    S["t"] = asyncio.create_task(job())
    async def out():
        while (x := await q.get()) is not None: yield x
    return StreamingResponse(out())
@app.get("/stop")
async def stop():
    async def out():
        text = ""; g = model()
        try:
            async for x in g: text += x; yield x
            S["saved"]["stop"] = (text, "done")
        except asyncio.CancelledError: S["saved"]["stop"] = (text, "broken off"); raise
        finally: await g.aclose()
    return StreamingResponse(out())
@app.get("/keep")
async def keep():
    q = asyncio.Queue()
    async def job():
        text = ""
        async for x in model(): text += x; await q.put(x)
        S["saved"]["keep"] = (text, "done"); await q.put(None)
    S["t"] = asyncio.create_task(job())
    async def out():
        while (x := await q.get()) is not None: yield x
    return StreamingResponse(out())
async def main():
    url = serve(app); print("answer of 100 words, the tab's closed after 20\nway                              | model writes | saved for later | when she comes back")
    async with httpx.AsyncClient() as h:
        for w, n in (("ignore", "notices nothing"), ("stop", "breaks off, keeps what's there"), ("keep", "goes on writing, keeps it all")):
            S["written"] = 0; k = 0
            async with h.stream("GET", f"{url}/{w}") as r:
                async for x in r.aiter_text():
                    k += x.count(" ")
                    if k >= 20: break
            await asyncio.sleep(.7); t = S["saved"].get(w); print(f"{n:32} | {S['written']:12} | {len(t[0].split()) if t else 0:15} | {'nothing, asks again' if not t else 'the whole answer' if t[1] == 'done' else 'the beginning, “continue?”'}")
if __name__ == "__main__": asyncio.run(main())
