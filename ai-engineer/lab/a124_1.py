# Purpose: 60 people ask at the same moment, each answer means 0.5 seconds of waiting for the model. Three ways to write the same handler in FastAPI. How long does the last one wait, and does the server still answer “are you alive?” meanwhile?
import asyncio, time, httpx
from fastapi import FastAPI
from provider import serve
app = FastAPI()
@app.get("/blocks")
async def blocks(): time.sleep(.05); return "ok"          # async, but waits with a blocking call: nobody else gets a turn (0.05 s, otherwise it would take half a minute)
@app.get("/threads")
def threads(): time.sleep(.5); return "ok"          # an ordinary function: FastAPI puts it into a thread, of which there are 40
@app.get("/waits")
async def waits(): await asyncio.sleep(.5); return "ok"          # await: “wake me when it's there”, meanwhile the others go on
@app.get("/health")
async def health(): return "alive"
async def main():
    url = serve(app); print("60 people at once; waiting time for the model 0.5 s (first line: 0.05)\nhandler                         | the last one waits | “are you alive?” meanwhile")
    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=200), timeout=60) as h:
        for p, n in (("blocks", "async def + time.sleep"), ("threads", "def (threads)"), ("waits", "async def + await")):
            t = time.perf_counter(); jobs = [asyncio.create_task(h.get(f"{url}/{p}")) for _ in range(60)]; await asyncio.sleep(.02); a = time.perf_counter(); await h.get(f"{url}/health"); b = time.perf_counter() - a; await asyncio.gather(*jobs); print(f"{n:31} | {time.perf_counter() - t:16.1f} s | {b * 1000:,.0f} ms")
if __name__ == "__main__": asyncio.run(main())
