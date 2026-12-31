# Purpose: start a real OpenAI-style server for a small open model, call it with the usual client, and see that it answers one request at a time.
import asyncio, time, httpx
from openai import OpenAI
from llmserve import start, stop, memory_mb, astream

p, url, secs = start("qwen3-0.6b-q4.gguf", port=8019)           # the same idea as: vllm serve Qwen/Qwen3-0.6B
try:
    print(f"server ready in {secs:.1f} s, using {memory_mb(p):,.0f} MB of memory (model file 378 MB)")

    client = OpenAI(base_url=url + "/v1", api_key="not-needed")      # the client code is the same for vLLM, llama.cpp or a provider
    t = time.time()
    r = client.chat.completions.create(model="qwen3-0.6b", temperature=0, max_tokens=40,
            messages=[{"role": "user", "content": "In one sentence: why do customers return a kettle? /no_think"}])
    print(f"one answer in {time.time()-t:.2f} s: {r.usage.prompt_tokens} pieces in, {r.usage.completion_tokens} out")
    print("  ", r.choices[0].message.content.split("</think>")[-1].strip()[:110])

    async def four_at_once():
        async with httpx.AsyncClient(timeout=None) as c:
            t0 = time.time()
            res = await asyncio.gather(*[astream(url, f"Name {k} reasons to buy a kettle.", 32, c) for k in (2, 3, 4, 5)])
            return [(x["start"] + x["ttft"] - t0, x["start"] + x["total"] - t0) for x in res]
    print("four users send at the same moment (32 pieces each):")
    for k, (first, done) in enumerate(sorted(asyncio.run(four_at_once()), key=lambda x: x[1]), 1):
        print(f"  user {k}: first piece after {first:4.1f} s, done after {done:4.1f} s")
finally:
    stop(p)

# The same two requests against this server's default setting, which stops a running answer when a new one arrives
p2, url2, _ = start("qwen3-0.6b-q4.gguf", port=8020, extra=["--interrupt_requests", "True"])
async def count(c, text, wait):
    await asyncio.sleep(wait); n = 0
    try:
        async with c.stream("POST", url2 + "/v1/completions", json={"prompt": text, "max_tokens": 32, "temperature": 0, "stream": True}) as r:
            async for line in r.aiter_lines(): n += line.startswith("data: {")
        return "the whole answer"
    except httpx.HTTPError as e: return f"cut off after {n} pieces ({type(e).__name__})"
async def two():
    async with httpx.AsyncClient(timeout=None) as c:
        return await asyncio.gather(count(c, "Name 5 reasons to buy a kettle.", 0), count(c, "Name 5 reasons to buy a fan.", 0.6))
try:
    a, b = asyncio.run(two())
    print(f"default setting (interrupt_requests on): user 1 got {a}; user 2 got {b}")
finally:
    stop(p2)
