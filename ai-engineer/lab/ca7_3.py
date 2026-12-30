# Purpose: three stages that work at the same time, really built with asyncio: the model writes, the voice makes sound out of each sentence, the line plays it. Times as in life, only 20 times faster. How soon is something to be heard, and what lies around uselessly when the customer interrupts?
import asyncio, time
F = 20; TEXT = "Your lamp is on its way. It left Pune this morning. It will be with you tomorrow between ten and two. If nobody is at home the driver leaves it with a neighbour. Shall I send you the link by message?".split()
nap = lambda s: asyncio.sleep(s / F)
async def model(out):          # 25 words a second, after 0.35 s
    await nap(.35)
    for w in TEXT: await nap(.04); await out.put(w)
    await out.put(None)
async def voice(inp, out, whole):          # makes sound 8 times faster than it's played
    part = []
    while True:
        w = await inp.get(); part += [w] if w else []
        if part and (w is None or (not whole and w[-1] in ".?")): sec = len(part) * .36; await nap(.12 + sec / 8); await out.put((" ".join(part), sec)); part = []
        if w is None: await out.put(None); return
async def line(inp, log, t0):          # plays in real time
    while (x := await inp.get()): log["first"] = log.get("first", (time.time() - t0) * F); await nap(x[1]); log["heard"] = log.get("heard", 0) + x[1]
async def call(whole=False, room=99, stop=None):          # room: how many finished sentences may lie ready
    a, b, log, t0 = asyncio.Queue(), asyncio.Queue(room), {}, time.time(); T = [asyncio.create_task(c) for c in (model(a), voice(a, b, whole), line(b, log, t0))]
    if stop: await nap(stop); log["waste"] = sum(x[1] for x in b._queue if x); [t.cancel() for t in T]; return log
    await asyncio.gather(*T); log["all"] = (time.time() - t0) * F; return log
if __name__ == "__main__":
    w, s = asyncio.run(call(True)), asyncio.run(call()); print(f"first the whole answer, then speak: first sound after {w['first']:.1f} s\nsentence by sentence:               first sound after {s['first']:.1f} s (the end after {w['all']:.0f} and {s['all']:.0f} s)\n")
    for r in (99, 1): x = asyncio.run(call(room=r, stop=4)); print(f"customer interrupts after 4 s, {'unlimited' if r > 9 else 'one sentence'} in stock: {x['waste']:.1f} s of sound made for nothing")
