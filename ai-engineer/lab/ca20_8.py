# Purpose: solution to the exercise: many models, one line. Each piece carries the number of its column. One column that's slow, breaks off or is stopped by the person never holds up the others.
import asyncio
async def side_by_side(columns, stop=None):          # columns: {number: async generator}; stop: {number: asyncio.Event}
    box, stop = asyncio.Queue(), stop or {}
    async def one(k, gen):
        try:
            async for w in gen:
                if k in stop and stop[k].is_set(): await box.put((k, "stopped", None)); return
                await box.put((k, "word", w))
            await box.put((k, "done", None))
        except asyncio.CancelledError: raise
        except Exception as e: await box.put((k, "error", str(e)))
    T = [asyncio.create_task(one(k, g)) for k, g in columns.items()]; open_ = len(T)
    try:
        while open_:
            m = await box.get(); open_ -= m[1] != "word"; yield m
    finally: [t.cancel() for t in T]; await asyncio.gather(*T, return_exceptions=True)          # page closed: everything's stopped, nothing goes on writing for nobody
async def model(name, n, pause, breaks=None):
    for i in range(n):
        await asyncio.sleep(pause)
        if breaks == i: raise RuntimeError("connection lost")
        yield f"{name}{i}"
async def main():
    halt = asyncio.Event(); got, ends = {}, {}
    async for k, what, x in side_by_side({1: model("a", 5, .002), 2: model("b", 50, .002), 3: model("c", 9, .002, breaks=3), 4: model("d", 3, .02)}, stop={2: halt}):
        if what == "word": got.setdefault(k, []).append(x)
        else: ends[k] = what if what != "error" else f"error: {x}"; print(f"column {k}: {len(got.get(k, []))} words, {ends[k]}")
        if len(got.get(2, [])) == 6: halt.set()
    assert got[1] == [f"a{i}" for i in range(5)] and got[3] == ["c0", "c1", "c2"] and len(got[4]) == 3, "order within a column, the others go on"
    assert ends == {1: "done", 2: "stopped", 3: "error: connection lost", 4: "done"} and len(got[2]) < 10; g = side_by_side({1: model("x", 1000, .001)}); await g.__anext__(); await g.aclose(); assert len(asyncio.all_tasks()) == 1, "closed: nothing goes on"; print("everything right")
if __name__ == "__main__": asyncio.run(main())
