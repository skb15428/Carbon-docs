# providers.py: two pretend model providers on this machine with different APIs, prices and faults ("north", OpenAI style; "south", Anthropic style). They answer instantly-ish, can fail or be down, and count what they would bill. Used by build B20 and later.
import asyncio, os, random, threading, time
os.environ.setdefault("TIKTOKEN_CACHE_DIR", "/home/claude/tikcache")
import tiktoken, uvicorn
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route

ENC = tiktoken.get_encoding("cl100k_base")
def ntok(s): return len(ENC.encode(s))

class Provider:
    def __init__(s, name, style, ms=300, token_ms=4, seed=0, key=None):
        s.name, s.style, s.key = name, style, key or f"key-{name[0]}"                                # style: "openai" or "anthropic"
        s.cfg = dict(fail=0., down=(0, 0), ms=ms, token_ms=token_ms, status=503, hang=(0, 0))
        s.bill = dict(requests=0, input=0, output=0, errors=0); s.r = random.Random(seed)
    def reset(s, **k):
        s.cfg.update(dict(fail=0., down=(0, 0), status=503, version=1, hang=(0, 0)), **k); s.bill = {k: 0 for k in s.bill}
    def down_for(s, seconds): t = time.monotonic(); s.cfg["down"] = (t, t + seconds)
    def answer(s, question, n):
        v = s.cfg.get("version", 1); base = f"[{s.name}{'' if v == 1 else f' v{v}'}] About “{question[:50]}”: " + "the shop’s rules say this, step by step. " * 40
        return ENC.decode(ENC.encode(base)[:n])
    async def handle(s, req):
        body = await req.json(); s.bill["requests"] += 1
        key = req.headers.get("authorization", "").removeprefix("Bearer ") if s.style == "openai" else req.headers.get("x-api-key", "")
        if key != s.key: return JSONResponse({"error": {"message": "invalid key"}}, 401)
        if s.style == "anthropic" and "max_tokens" not in body: return JSONResponse({"error": {"message": "max_tokens is required"}}, 400)
        now = time.monotonic()
        if s.cfg["down"][0] <= now < s.cfg["down"][1] or s.r.random() < s.cfg["fail"]:
            s.bill["errors"] += 1; return JSONResponse({"error": {"message": "unavailable"}}, s.cfg["status"])
        msgs = body["messages"]; system = body.get("system", "") if s.style == "anthropic" else ""
        n_in = ntok(system) + sum(ntok(m["content"]) + 4 for m in msgs)
        q = msgs[-1]["content"]; text = s.answer(q, min(body.get("max_tokens", 256), 40 + sum(map(ord, q)) % 41)); n_out = ntok(text)   # answers of 40–80 pieces, unless cut by max_tokens
        if s.cfg["hang"][0] <= now < s.cfg["hang"][1]: await asyncio.sleep(30)          # stuck: answers far too late
        await asyncio.sleep(s.cfg["ms"] / 1000 * s.r.lognormvariate(0, .3) + n_out * s.cfg["token_ms"] / 1000)
        s.bill["input"] += n_in; s.bill["output"] += n_out
        if s.style == "openai":
            return JSONResponse({"model": body["model"], "choices": [{"message": {"role": "assistant", "content": text}, "finish_reason": "stop"}],
                                 "usage": {"prompt_tokens": n_in, "completion_tokens": n_out}})
        return JSONResponse({"model": body["model"], "content": [{"type": "text", "text": text}], "stop_reason": "end_turn",
                             "usage": {"input_tokens": n_in, "output_tokens": n_out}})
    def start(s, port):
        path = "/v1/chat/completions" if s.style == "openai" else "/v1/messages"
        app = Starlette(routes=[Route(path, s.handle, methods=["POST"])])
        srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error", lifespan="off"))
        threading.Thread(target=srv.run, daemon=True).start()
        while not srv.started: time.sleep(.02)
        s.url = f"http://127.0.0.1:{port}{path}"; return s

def start_both(north_port=8701, south_port=8702):
    return Provider("north", "openai", ms=300, seed=1).start(north_port), Provider("south", "anthropic", ms=200, seed=2).start(south_port)
