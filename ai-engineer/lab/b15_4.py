# Purpose: step 4: streaming. The same 200 pieces, once in one answer and once piece by piece (server-sent events). When the first word appears, when the last, and how to notice an answer that broke off in the middle.
import asyncio, json, time, httpx
import llmfake as F
async def whole(c, url, n): t = time.perf_counter(); r = await c.post(url, json={"max_tokens": n}); return time.perf_counter() - t, time.perf_counter() - t
async def stream(c, url, n):
    t = time.perf_counter(); first = None; text = []; done = False
    async with c.stream("POST", url, json={"max_tokens": n, "stream": True}) as r:
        async for line in r.aiter_lines():
            if not line.startswith("data: "): continue
            if line == "data: [DONE]": done = True; break
            text.append(json.loads(line[6:])["t"]); first = first or time.perf_counter() - t
    return first, time.perf_counter() - t, len(text), done
async def main():
    url = F.start(8796)
    async with httpx.AsyncClient(timeout=30) as c:
        F.reset(ms=200, token_ms=20); a, b = await whole(c, url, 200); print(f"one answer:      first word after {a:4.2f} s, all of it after {b:4.2f} s")
        F.reset(ms=200, token_ms=20); f, b, n, d = await stream(c, url, 200); print(f"piece by piece:  first word after {f:4.2f} s, all of it after {b:4.2f} s, {n} pieces, ended with [DONE]: {d}")
        F.reset(ms=200, token_ms=20, cut=120); f, b, n, d = await stream(c, url, 200); print(f"\nthe line breaks after 120 pieces: got {n} pieces, ended with [DONE]: {d} → {'mark it as incomplete, do not show it as the answer' if not d else ''}")
asyncio.run(main())
