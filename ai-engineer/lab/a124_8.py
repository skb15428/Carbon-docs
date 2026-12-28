# Purpose: the heart of a chat backend as an exercise: the question's saved before the model's asked, the answer's written down as it comes, people can press “stop”, lose the line and come back, and the same conversation never gets two answers at once.
import asyncio
class Chat:
    def __init__(s, model): s.model, s.rows, s.live, s.jobs = model, {}, {}, {}          # rows: conversation → list of messages; live: a bell that rings when something new is there
    def restart(s):          # after a crash: whatever was still running is marked
        for m in (m for c in s.rows.values() for m in c if m["state"] == "running"): m["state"] = "broken off"
    async def send(s, conv, text, id_):
        C = s.rows.setdefault(conv, [])
        if any(m["id"] == id_ for m in C): return len(C) - 1 if C[-1]["id"] == id_ + "/a" else next(i for i, m in enumerate(C) if m["id"] == id_ + "/a")          # clicked twice: the same answer
        if C and C[-1]["state"] == "running": raise RuntimeError("one answer at a time")
        C.append(dict(id=id_, role="user", parts=[text], state="done")); C.append(dict(id=id_ + "/a", role="assistant", parts=[], state="running")); k = (conv, len(C) - 1); s.live[k] = asyncio.Condition(); s.jobs[k] = asyncio.create_task(s._write(k, [("".join(m["parts"]), m["role"]) for m in C[:-1]])); return k[1]
    async def _write(s, k, history):
        m, g = s.rows[k[0]][k[1]], s.model(history)
        async def ring():
            async with s.live[k]: s.live[k].notify_all()
        try:
            async for x in g: m["parts"].append(x); await ring()
            m["state"] = "done"
        except asyncio.CancelledError: m["state"] = "stopped"
        except Exception: m["state"] = "broken off"
        finally: await g.aclose(); s.jobs.pop(k, None); await ring()
    async def read(s, conv, i, after=-1):          # as often as you like, from any place: (number, piece)
        m = s.rows[conv][i]; k = (conv, i); n = after + 1
        while True:
            while n < len(m["parts"]): yield n, m["parts"][n]; n += 1
            if m["state"] != "running": return
            async with s.live[k]:
                if n >= len(m["parts"]) and m["state"] == "running": await s.live[k].wait()
    async def stop(s, conv, i):
        j = s.jobs.get((conv, i))
        if j: j.cancel(); await asyncio.gather(j, return_exceptions=True)
if __name__ == "__main__":
    wrote = [0]
    async def model(history):
        for i in range(30): await asyncio.sleep(.003); wrote[0] += 1; yield f"{i} "
    async def main():
        C = Chat(model); i = await C.send("c1", "Hello?", "m1"); assert C.rows["c1"][0]["parts"] == ["Hello?"] and wrote[0] == 0; print("question saved before the model has written anything")
        a = []
        async for n, x in C.read("c1", i):
            a.append(n)
            if n == 9: break
        b = [n async for n, _ in C.read("c1", i, after=9)]; assert a + b == list(range(30)) and wrote[0] == 30; print("line lost after 10, back again: nothing missing, nothing double, one call")
        assert await C.send("c1", "Hello?", "m1") == i and len(C.rows["c1"]) == 2; print("“send” clicked twice: one answer")
        j = await C.send("c1", "And now?", "m2")
        try: await C.send("c1", "Hey!", "m3"); assert 0
        except RuntimeError as e: print("second question while it's writing:", e)
        await asyncio.sleep(.02); await C.stop("c1", j); w = wrote[0]; await asyncio.sleep(.05); m = C.rows["c1"][j]; assert m["state"] == "stopped" and 0 < len(m["parts"]) < 30 and wrote[0] == w; print(f"stop: {len(m['parts'])} pieces kept, the model writes nothing more")
        k = await C.send("c2", "x", "m9"); two = await asyncio.gather(*[asyncio.create_task(_all(C, k)) for _ in range(2)]); assert two[0] == two[1] == 30; print("two devices look at the same answer: both see all of it")
        C.rows["c3"] = [dict(id="q/a", role="assistant", parts=["You have"], state="running")]; C.restart(); assert C.rows["c3"][0]["state"] == "broken off"; print("after a crash: marked as broken off, not running forever")
    async def _all(C, k): return len([1 async for _ in C.read("c2", k)])
    asyncio.run(main())
