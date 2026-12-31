# slowmodel.py: a pretend model server on this machine for the async builds: /chat answers after a set delay, /stream sends the answer piece by piece, it refuses with 429 above a set number of requests at once, and it counts how many requests ran together, how many pieces it generated and how many streams the client abandoned. Used by build B29.
import asyncio, threading, time
import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, StreamingResponse
from starlette.routing import Route
class Model:
    def __init__(s, ms=500, piece_ms=20, pieces=40, limit=1000):
        s.ms, s.piece_ms, s.pieces, s.limit = ms, piece_ms, pieces, limit; s.reset()
    def reset(s, **k):
        for a, v in k.items(): setattr(s, a, v)
        s.now = s.peak = s.done = s.refused = s.generated = s.abandoned = 0
    async def chat(s, req: Request):
        body = await req.json()
        if s.now >= s.limit: s.refused += 1; return JSONResponse({"error": "too many requests"}, 429)
        s.now += 1; s.peak = max(s.peak, s.now)
        try:
            await asyncio.sleep(body.get("ms", s.ms) / 1000)
            if body.get("fail"): return JSONResponse({"error": "model error"}, 500)
            s.done += 1; return JSONResponse({"answer": f"Answer to {body.get('q', '')!r}"})
        finally: s.now -= 1
    async def stream(s, req: Request):
        body = await req.json(); n = body.get("pieces", s.pieces)
        async def gen():
            s.now += 1; s.peak = max(s.peak, s.now); sent = 0
            try:
                await asyncio.sleep(body.get("first_ms", 200) / 1000)
                for i in range(n):
                    if await req.is_disconnected(): s.abandoned += 1; return          # the client went away: stop paying for pieces
                    s.generated += 1; sent += 1
                    yield f"data: piece{i} \n\n"
                    await asyncio.sleep(s.piece_ms / 1000)
                yield "data: [DONE]\n\n"
            except asyncio.CancelledError: s.abandoned += 1; raise                     # newer servers cancel the generator when the client leaves
            finally: s.now -= 1
        return StreamingResponse(gen(), media_type="text/event-stream")
    async def stats(s, req): return JSONResponse(dict(now=s.now, peak=s.peak, done=s.done, refused=s.refused, generated=s.generated, abandoned=s.abandoned))
    def start(s, port=8731):
        app = Starlette(routes=[Route("/chat", s.chat, methods=["POST"]), Route("/stream", s.stream, methods=["POST"]), Route("/stats", s.stats)])
        srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error", limit_concurrency=5000, backlog=4096))
        threading.Thread(target=srv.run, daemon=True).start()
        while not srv.started: time.sleep(.02)
        return f"http://127.0.0.1:{port}"
