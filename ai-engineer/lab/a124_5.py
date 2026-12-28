# Purpose: somebody presses “stop”. Does everything behind it really stop? Three programs: listens no more but lets it go on, breaks off but forgets to tidy up, and does both. Counted: tokens written for nothing, and whether the 5 places are free again afterwards.
import asyncio
class World:
    def __init__(s): s.places, s.written, s.log = asyncio.Semaphore(5), 0, []
    async def model(s, n=100):
        try:
            for i in range(n): await asyncio.sleep(.002); s.written += 1; yield i
        finally: s.log.append("line to the model closed")
async def lets_run(W):          # starts a task and forgets about it
    async def job():
        async with W.places:
            async for _ in W.model(): pass
    W.t = asyncio.create_task(job()); await asyncio.shield(W.t)
async def forgets(W):          # takes a place and only gives it back at the regular end
    await W.places.acquire(); 
    async for _ in W.model(): pass
    W.places.release()
async def tidy(W):          # “with” and “finally”: whatever happens, it's tidied up
    async with W.places:
        g = W.model()
        try:
            async for _ in g: pass
        finally: await g.aclose()
async def main():
    print("5 places; 5 people press “stop” after 20 tokens each\nprogram                         | tokens written afterwards | free places afterwards | next question")
    for n, f in (("listens no more, lets it run", lets_run), ("breaks off, forgets the place", forgets), ("breaks off and tidies up", tidy)):
        W = World(); T = [asyncio.create_task(f(W)) for _ in range(5)]; await asyncio.sleep(.055); [t.cancel() for t in T]; await asyncio.gather(*T, return_exceptions=True); w = W.written; free = W.places._value
        try: await asyncio.wait_for(W.places.acquire(), .05); nxt = "is answered at once"
        except asyncio.TimeoutError: nxt = "waits"
        await asyncio.sleep(.4); print(f"{n:31} | {W.written - w:25} | {free:22} | {nxt if free or W.places._value else 'waits forever'}")
if __name__ == "__main__": asyncio.run(main())
