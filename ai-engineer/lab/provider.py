# provider.py: three pretend model providers on your own computer, each with its own format (like OpenAI, Anthropic and Google), with streaming, waiting times and faults that can be switched on. For trying out gateways, retries and backends without a key and without costs. Install: pip install fastapi uvicorn httpx
import asyncio, json, random, threading, time, uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
WORDS = "The kettle holds 1.7 litres and costs 1,499 rupees . It has a warranty of two years and can be sent back within 45 days .".split()
def serve(app):          # start an app in a thread, returns its address
    s = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=0, log_level="critical")); threading.Thread(target=s.run, daemon=True).start()
    while not s.started: time.sleep(.01)
    app.state.server = s; return f"http://127.0.0.1:{s.servers[0].sockets[0].getsockname()[1]}"
class Provider:
    def __init__(s, kind, ttft=.05, per=.005, n=25): s.kind, s.ttft, s.per, s.n, s.down, s.fail, s.hang, s.cut, s.stall, s.seen, s.written, s.busy, s.limit = kind, ttft, per, n, False, 0., 0., None, None, [], 0, 0, None; s.app = FastAPI(); s.app.post({"openai": "/v1/chat/completions", "anthropic": "/v1/messages", "google": "/v1beta/models/{model}:streamGenerateContent"}[kind])(s.answer); s.url = serve(s.app)
    async def answer(s, req: Request):
        b = await req.json(); s.seen.append((dict(req.headers), b))
        if s.limit is not None and s.busy >= s.limit: return JSONResponse({"error": {"message": "rate limit"}}, 429, {"Retry-After": "1"})
        if s.down or random.random() < s.fail: await asyncio.sleep(.02); return JSONResponse({"error": {"message": "overloaded"}}, 503)
        n = min(s.n, b.get("max_tokens") or b.get("generationConfig", {}).get("maxOutputTokens") or 10 ** 9); inp = len(json.dumps(b)) // 4
        async def out():
            s.busy += 1
            try:
                if s.hang: await asyncio.sleep(s.hang)
                await asyncio.sleep(s.ttft)
                for i in range(n):
                    if s.cut is not None and i >= s.cut: raise RuntimeError("connection lost")
                    if s.stall == i: await asyncio.sleep(20)          # suddenly nothing more comes, but the line stays open
                    s.written += 1; yield s.event(WORDS[i % len(WORDS)] + " ", None, inp, i + 1); await asyncio.sleep(s.per)
                yield s.event("", "stop" if n == s.n else "length", inp, n)
            finally: s.busy -= 1
        return StreamingResponse(out(), media_type="text/event-stream")
    def event(s, t, end, i, o):
        if s.kind == "openai": d = {"choices": [{"index": 0, "delta": {"content": t} if t else {}, "finish_reason": end}]}; d |= {"usage": {"prompt_tokens": i, "completion_tokens": o}} if end else {}; return f"data: {json.dumps(d)}\n\n" + ("data: [DONE]\n\n" if end else "")
        if s.kind == "anthropic": return f"event: content_block_delta\ndata: {json.dumps({'type': 'content_block_delta', 'index': 0, 'delta': {'type': 'text_delta', 'text': t}})}\n\n" if not end else f"event: message_delta\ndata: {json.dumps({'type': 'message_delta', 'delta': {'stop_reason': {'stop': 'end_turn', 'length': 'max_tokens'}[end]}, 'usage': {'input_tokens': i, 'output_tokens': o}})}\n\n"
        return f"data: {json.dumps({'candidates': [{'content': {'role': 'model', 'parts': [{'text': t}]}} | ({'finishReason': {'stop': 'STOP', 'length': 'MAX_TOKENS'}[end]} if end else {})], 'usageMetadata': {'promptTokenCount': i, 'candidatesTokenCount': o}})}\n\n"
