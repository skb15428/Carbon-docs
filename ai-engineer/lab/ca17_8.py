# Purpose: solution to the exercise: a small but complete server for a language model, with asyncio: a door with a limit, a round in which everybody gets a word, streaming to each, a place that becomes free when somebody leaves. The model itself is a stand-in; everything around it is real.
import asyncio, time
class Full(Exception): pass
class Engine:
    def __init__(s, model, seats=32, queue=64): s.model, s.seats, s.W, s.A, s.limit, s.rounds, s.wake = model, seats, [], [], queue, 0, asyncio.Event()
    async def ask(s, prompt, most=50):          # an answer word by word: async for word in engine.ask("…")
        if len(s.W) >= s.limit: raise Full("busy, please try again in 2 s")
        r = dict(text=prompt, out=[], most=most, box=asyncio.Queue(), gone=False); s.W.append(r); s.wake.set()
        try:
            while (w := await r["box"].get()) is not None: yield w
        finally: r["gone"] = True          # finished, cancelled, page closed: the place becomes free at the next round
    async def run(s):
        while True:
            s.A = [r for r in s.A if not r["gone"]]; s.W = [r for r in s.W if not r["gone"]]
            while s.W and len(s.A) < s.seats: s.A.append(s.W.pop(0))
            if not s.A: s.wake.clear(); await s.wake.wait(); continue
            words = await s.model([r["text"] + "".join(r["out"]) for r in s.A]); s.rounds += 1          # one round for everybody together
            for r, w in zip(s.A, words):
                if w is not None: r["out"].append(w); r["box"].put_nowait(w)
                if w is None or len(r["out"]) >= r["most"]: r["box"].put_nowait(None); r["gone"] = True
async def stand_in(texts): await asyncio.sleep(.002 + .00001 * len(texts)); return [None if t.count("·") >= int(t.split("#")[1].split(" ")[0]) else "·" for t in texts]          # “#7 …” → seven words, then the end
async def main():
    e = Engine(stand_in, seats=32, queue=100); job = asyncio.create_task(e.run()); t = time.perf_counter()
    async def person(n): return len([w async for w in e.ask(f"#{n} hello")])
    N = [5 + 7 * i % 40 for i in range(100)]; got = await asyncio.gather(*(person(n) for n in N)); assert got == N, "everybody gets exactly his words"; print(f"100 people, {sum(N):,} words, {e.rounds} rounds, {time.perf_counter() - t:.2f} s (one by one {sum(N) * .002:.1f} s)")
    async def leaves():
        async for _ in e.ask("#1000 long", most=1000): return          # closes the page after one word
    await leaves(); await asyncio.sleep(.02); assert not e.A, "whoever leaves gives up his place"
    small = Engine(stand_in, seats=1, queue=1); small.W.append({})
    try: await small.ask("#3 x").__anext__(); assert False
    except Full: pass          # full: say so at once
    job.cancel(); print("everything right")
if __name__ == "__main__": asyncio.run(main())
