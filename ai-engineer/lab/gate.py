# gate.py: a small gateway: one address and one format (OpenAI's) for three providers with three formats. Translates question and answer piece by piece while it's running. Used by the pages 117, 118 and 123.
import json, time, httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
def to(kind, model, b):          # our format → the provider's: path, headers, content
    sys = " ".join(m["content"] for m in b["messages"] if m["role"] == "system"); rest = [m for m in b["messages"] if m["role"] != "system"]
    if kind == "openai": return "/v1/chat/completions", "Authorization", {"model": model, "messages": b["messages"], "stream": True, "stream_options": {"include_usage": True}} | ({"max_tokens": b["max_tokens"]} if "max_tokens" in b else {})
    if kind == "anthropic": return "/v1/messages", "x-api-key", {"model": model, "messages": rest, "max_tokens": b.get("max_tokens", 1024), "stream": True} | ({"system": sys} if sys else {})          # system extra, max_tokens is compulsory
    return f"/v1beta/models/{model}:streamGenerateContent?alt=sse", "x-goog-api-key", {"contents": [{"role": {"assistant": "model"}.get(m["role"], "user"), "parts": [{"text": m["content"]}]} for m in rest], "generationConfig": {"maxOutputTokens": b.get("max_tokens", 1024)}} | ({"systemInstruction": {"parts": [{"text": sys}]}} if sys else {})
END = {"stop": "stop", "length": "length", "end_turn": "stop", "max_tokens": "length", "STOP": "stop", "MAX_TOKENS": "length"}
def back(kind, d):          # one event of the provider → text, reason for the end, tokens in and out
    if kind == "openai": c = d["choices"][0]; u = d.get("usage"); return c["delta"].get("content", ""), END.get(c["finish_reason"]), (u["prompt_tokens"], u["completion_tokens"]) if u else None
    if kind == "anthropic": return (d["delta"]["text"], None, None) if d["type"] == "content_block_delta" else ("", END.get(d["delta"].get("stop_reason")), (d["usage"]["input_tokens"], d["usage"]["output_tokens"]))
    c, u = d["candidates"][0], d["usageMetadata"]; e = END.get(c.get("finishReason")); return "".join(p["text"] for p in c["content"]["parts"]), e, (u["promptTokenCount"], u["candidatesTokenCount"]) if e else None
class Broken(Exception): pass
async def call(http, prov, model, key, b, timeout=5.):          # one attempt; yields (text, end, tokens); Broken if it goes wrong before or in the middle
    path, head, body = to(prov.kind, model, b)
    try:
        async with http.stream("POST", prov.url + path, json=body, headers={head: ("Bearer " if head == "Authorization" else "") + key}, timeout=httpx.Timeout(5., read=timeout)) as r:
            if r.status_code != 200: await r.aread(); raise Broken(r.status_code)
            async for line in r.aiter_lines():
                if line.startswith("data: ") and line != "data: [DONE]": yield back(prov.kind, json.loads(line[6:]))
    except httpx.HTTPError as e: raise Broken(type(e).__name__)
def piece(t, end=None, use=None): d = {"choices": [{"index": 0, "delta": {"content": t} if t else {}, "finish_reason": end}]}; return f"data: {json.dumps(d | ({'usage': {'prompt_tokens': use[0], 'completion_tokens': use[1]}} if use else {}))}\n\n"
async def ask(http, url, model, text="How much does the kettle hold?", key="demo", **kw):          # a client: returns text, end, tokens, time to the first piece, whole time
    t = time.perf_counter(); out, first, end, use = "", None, None, None
    async with http.stream("POST", url + "/v1/chat/completions", json={"model": model, "messages": [{"role": "system", "content": "Answer briefly."}, {"role": "user", "content": text}], **kw}, headers={"Authorization": f"Bearer {key}"}, timeout=30) as r:
        if r.status_code != 200: await r.aread(); return dict(code=r.status_code, text=r.text, time=time.perf_counter() - t, head=dict(r.headers))
        async for line in r.aiter_lines():
            if line.startswith("data: ") and line != "data: [DONE]": p = back("openai", json.loads(line[6:])); out += p[0]; first = first or time.perf_counter() - t; end, use = p[1] or end, p[2] or use
    return dict(code=200, text=out, end=end, use=use, first=first, time=time.perf_counter() - t)
