# llmfake.py: a pretend model service on this machine, for testing clients: it can be slow, overloaded (429), broken (503), down for a while, hang for ever, and stream its answer piece by piece. It counts everything it does. Used by build B15.
import asyncio, json, random, threading, time
import uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse, StreamingResponse
from starlette.routing import Route
CFG = dict(capacity=16, fail=0., hang=0., ms=200, token_ms=20, down=(0, 0), cut=0, slow=0., seed=0)
STATS = dict(now=0, most=0, requests=0, refused=0, failed=0, tokens=0, started=0)
R = random.Random(0)
def reset(**k): CFG.update(dict(capacity=16, fail=0., hang=0., ms=200, token_ms=20, down=(0, 0), cut=0, slow=0.), **k); STATS.update({x: 0 for x in STATS}); R.seed(CFG.get("seed", 0))
async def chat(req):
    STATS["requests"] += 1; k = STATS["requests"]; body = await req.json(); n = body.get("max_tokens", 20); t = time.monotonic()
    if CFG["down"][0] <= t < CFG["down"][1]: STATS["failed"] += 1; return JSONResponse({"error": "down"}, 503)
    if STATS["now"] >= CFG["capacity"]: STATS["refused"] += 1; return JSONResponse({"error": "too many at once"}, 429, headers={"Retry-After": "0.2"})
    if R.random() < CFG["fail"]: STATS["failed"] += 1; return JSONResponse({"error": "internal"}, 503)
    hang = CFG["hang"] > 0 and k % round(1 / CFG["hang"]) == 7;          # exactly 1 in 50, not by chance
    STATS["now"] += 1; STATS["most"] = max(STATS["most"], STATS["now"]); STATS["started"] += 1
    if not body.get("stream"):
        slow = 5 if req.headers.get("x-slow") or (CFG["slow"] and R.random() < CFG["slow"]) else 1          # a few are much slower: the tail
        try: await asyncio.sleep(3600 if hang else slow * R.lognormvariate(0, .3) * CFG["ms"] / 1000 + n * CFG["token_ms"] / 1000); STATS["tokens"] += n; return JSONResponse({"text": "ok " * n})          # waiting, then writing all of it
        finally: STATS["now"] -= 1
    async def gen():
        try:
            await asyncio.sleep(3600 if hang else (5 if req.headers.get("x-slow") or (CFG["slow"] and R.random() < CFG["slow"]) else 1) * CFG["ms"] / 1000)
            for i in range(n):
                if await req.is_disconnected(): return
                if CFG["cut"] and i == CFG["cut"]: return          # the line breaks in the middle: no [DONE]          # the client has gone: stop working
                STATS["tokens"] += 1; yield f"data: {json.dumps({'t': 'word%d ' % i if i % 50 else '₹ '})}\n\n".encode(); await asyncio.sleep(CFG["token_ms"] / 1000)
            yield b"data: [DONE]\n\n"
        finally: STATS["now"] -= 1
    return StreamingResponse(gen(), media_type="text/event-stream")
app = Starlette(routes=[Route("/v1/chat", chat, methods=["POST"])])
def start(port=8799):
    s = uvicorn.Server(uvicorn.Config(app, port=port, log_level="error", lifespan="off", timeout_keep_alive=30)); threading.Thread(target=s.run, daemon=True).start()
    while not s.started: time.sleep(.02)
    return f"http://127.0.0.1:{port}/v1/chat"
