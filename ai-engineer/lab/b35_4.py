# Purpose: step 4: a load test. The same OpenAI-style llama.cpp server, before (the base model with B34's long prompt) and after (the merged 8-bit model with the short prompt): 24 requests at 1, 2 and 4 at a time. Throughput, waits at p50 and p95, and what the server's prompt cache does to the long prompt.
import asyncio, json, os, statistics as st, time
import httpx
from lab import DIR
from llmserve import start, stop
from refund_agent import READ
from llama_cpp.llama_grammar import json_schema_to_gbnf
from refund_tune import SCHEMA, SHORT, TEST, as_trained
MSGS = [t[0] for t in TEST[:24]]
GBNF = json_schema_to_gbnf(json.dumps(SCHEMA))
async def one(c, url, system, text):                                         # before: the chat API, as B34 used it; after: the exact text the adapter was trained on
    t = time.perf_counter()
    if SHORT in system: r = await c.post(url + "/v1/completions", json={"prompt": as_trained(system, text), "temperature": 0, "max_tokens": 48, "grammar": GBNF})
    else: r = await c.post(url + "/v1/chat/completions", json={"messages": [{"role": "system", "content": system}, {"role": "user", "content": text + " /no_think"}], "temperature": 0, "max_tokens": 48, "response_format": {"type": "json_object", "schema": SCHEMA}})
    return time.perf_counter() - t, r.json()["usage"]["prompt_tokens"]
async def level(url, system, users):
    q = list(MSGS); res = []; t0 = time.perf_counter()
    async with httpx.AsyncClient(timeout=None) as c:
        async def user():
            while q: res.append(await one(c, url, system, q.pop(0)))
        await asyncio.gather(*[user() for _ in range(users)])
    w = sorted(x[0] for x in res); return {"users": users, "per_s": len(res) / (time.perf_counter() - t0), "p50": w[len(w) // 2], "p95": w[round(.95 * (len(w) - 1))], "tokens_in": st.mean(x[1] for x in res)}
async def main():
    out = {}
    for name, model, system in (("before: base 4-bit, B34's long prompt", "qwen3-0.6b-q4.gguf", READ), ("after: merged 8-bit, short prompt", "refund-q8_0.gguf", SHORT)):
        p, url, secs = start(model, port=8036)
        try:
            async with httpx.AsyncClient(timeout=None) as c:
                await one(c, url, system, "warm-up"); cold = [await one(c, url, "(" + str(i) + ") " + system, m) for i, m in enumerate(MSGS[:6])]   # a different first character each time: no prompt to reuse
            out[name] = {"cold_s": st.mean(x[0] for x in cold), "levels": [await level(url, system, u) for u in (1, 2, 4)]}
        finally: stop(p)
        print(f"{name}  (one request with no prompt to reuse: {out[name]['cold_s']:.2f} s)")
        for L in out[name]["levels"]: print(f"  {L['users']} at a time: {L['per_s']:.2f} messages a second   wait p50 {L['p50']:.2f} s, p95 {L['p95']:.2f} s   {L['tokens_in']:.0f} tokens in")
    b, a = out["before: base 4-bit, B34's long prompt"], out["after: merged 8-bit, short prompt"]
    print(f"\nafter against before, 1 at a time: {a['levels'][0]['per_s'] / b['levels'][0]['per_s']:.1f}× the messages a second; with no prompt to reuse: {b['cold_s'] / a['cold_s']:.1f}× faster per message")
    print("the server answers one request at a time, so more users only add waiting: messages a second stay flat while p95 grows")
    json.dump(out, open("/tmp/b35/load.json", "w"), indent=1)
asyncio.run(main())
