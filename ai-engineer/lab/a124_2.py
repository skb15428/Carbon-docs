# Purpose: an answer piece by piece over an ordinary web connection (server-sent events). What does it look like on the line? What happens if a proxy collects first? And if the train goes through a tunnel: can the person get the rest without everything beginning again?
import asyncio, json, time, httpx
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
from provider import WORDS, serve
app = FastAPI(); LOG, calls = {}, [0]          # everything that's been written, by number of the answer
async def writer(k):
    calls[0] += 1; LOG[k] = []
    for i, w in enumerate(WORDS): LOG[k].append(w); await asyncio.sleep(.02)
    LOG[k].append(None)
@app.get("/answer/{k}")
async def answer(k: str, req: Request):
    if k not in LOG: app.state.job = asyncio.create_task(writer(k)); await asyncio.sleep(0)
    async def out(i):
        quiet = 0.
        while True:
            if i < len(LOG[k]):
                w = LOG[k][i]
                if w is None: yield f"id: {i}\nevent: done\ndata: {{}}\n\n"; return
                yield f"id: {i}\ndata: {json.dumps({'text': w})}\n\n"; i += 1; quiet = 0.
            else:
                await asyncio.sleep(.005); quiet += .005
                if quiet > 1.: yield ": still there\n\n"; quiet = 0.          # a sign of life, so that no proxy closes the line
    return StreamingResponse(out(int(req.headers.get("last-event-id", -1)) + 1), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})
async def main():
    url = serve(app)
    async with httpx.AsyncClient() as h:
        got, last = [], None
        async with h.stream("GET", f"{url}/answer/a1") as r:
            raw = []
            async for line in r.aiter_lines():
                raw.append(line); last = line[4:] if line.startswith("id: ") else last
                if line.startswith("data: "): got.append(json.loads(line[6:])["text"])
                if len(got) == 9: break          # the tunnel
        print("on the line:\n  " + "\n  ".join(raw[:6])); print(f"\ntunnel after {len(got)} words, last number seen: {last}"); await asyncio.sleep(.2)
        async with h.stream("GET", f"{url}/answer/a1", headers={"Last-Event-ID": last}) as r:
            rest = [json.loads(l[6:]).get("text") async for l in r.aiter_lines() if l.startswith("data: ")]
        text = got + [w for w in rest if w]; print(f"back again: {len(text) - len(got)} words more, complete: {text == WORDS}, calls to the model: {calls[0]}")
        def seen(block, n=25, per=.02): return [((i // block + 1) * block) * per for i in range(n)]
        print(f"\na proxy that collects 4 kB first: first word after {seen(25)[0]:.1f} s instead of {seen(1)[0]:.2f} s: from outside there's no streaming any more")
if __name__ == "__main__": asyncio.run(main())
