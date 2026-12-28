# Purpose: one address for three providers with three different formats. What does the same question look like for each of them, what comes back, and how much time does the detour through the gateway cost?
import asyncio, json, httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from gate import ask, call, piece
from provider import Provider, serve
def gateway(models, keys):          # models: name for our programs → (provider, its model name)
    app = FastAPI(); app.state.http = httpx.AsyncClient(limits=httpx.Limits(max_connections=500))
    @app.post("/v1/chat/completions")
    async def chat(req: Request):
        b = await req.json()
        if b["model"] not in models: return JSONResponse({"error": {"message": f"unknown model {b['model']}"}}, 404)
        p, m = models[b["model"]]
        async def out():
            async for t, end, use in call(app.state.http, p, m, keys[p.kind], b): yield piece(t, end, use)
            yield "data: [DONE]\n\n"
        return StreamingResponse(out(), media_type="text/event-stream")
    return app
async def main():
    P = {k: Provider(k) for k in ("openai", "anthropic", "google")}; url = serve(gateway({"fast": (P["openai"], "gpt-mini"), "clever": (P["anthropic"], "claude"), "long": (P["google"], "gemini")}, {k: f"secret-{k}" for k in P}))
    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=500)) as h:
        print("the program always sends the same: model, messages, max_tokens\n")
        for m, k in (("fast", "openai"), ("clever", "anthropic"), ("long", "google")): a = await ask(h, url, m, max_tokens=6); head, b = P[k].seen[-1]; print(f"{m:6} → {k:9} fields: {', '.join(b)}\n       key in: {next(x for x in head if 'key' in x or x == 'authorization')}, comes back: “{a['text'].strip()}”, end: {a['end']}, tokens: {a['use']}")
        print("\nfirst piece of text, middle of all   | direct  | through the gateway")
        async def first(u, n): return sorted([x["first"] for _ in range(4) for x in await asyncio.gather(*[ask(h, u, "fast") for _ in range(n)])])
        for n in (1, 20): d, g = await first(P["openai"].url, n), await first(url, n); print(f"{n:3} at the same time                  | {d[len(d) // 2] * 1000:4.0f} ms | {g[len(g) // 2] * 1000:.0f} ms")
if __name__ == "__main__": asyncio.run(main())
