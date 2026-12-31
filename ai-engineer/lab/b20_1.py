# Purpose: one API over two providers: the two speak different formats; the gateway translates both ways, so the app always sends and gets the same shape, and the usual OpenAI client works against it.
import asyncio, threading, time, httpx, uvicorn
from openai import OpenAI
from providers import start_both
from gateway import Gateway, two_routes, app

north, south = start_both()
msgs = [{"role": "system", "content": "You answer for Kaveri Home."}, {"role": "user", "content": "Can I return a kettle after 40 days?"}]
raw = httpx.post(north.url, json={"model": "north-large", "messages": msgs, "max_tokens": 30}, headers={"authorization": "Bearer key-n"}).json()
print("north answers with:", sorted(raw), "→ text in choices[0].message.content, pieces in usage.prompt_tokens")
raw = httpx.post(south.url, json={"model": "south-small", "system": msgs[0]["content"], "messages": msgs[1:], "max_tokens": 30}, headers={"x-api-key": "key-s"}).json()
print("south answers with:", sorted(raw), "→ text in content[0].text, pieces in usage.input_tokens")
r = httpx.post(south.url, json={"model": "south-small", "messages": msgs, "max_tokens": 30}, headers={"authorization": "Bearer key-s"})
print(f"north's request sent to south: {r.status_code} {r.json()['error']['message']}")
r = httpx.post(south.url, json={"model": "south-small", "messages": msgs[1:]}, headers={"x-api-key": "key-s"})
print(f"south without max_tokens: {r.status_code} {r.json()['error']['message']}")

gw = Gateway(two_routes(north, south))
async def both(): return [await gw.chat("asha", m, msgs, 30) for m in ("large", "small")]
for r in asyncio.run(both()):
    print(f"gateway, {r['model']:11}: same shape {sorted(r)}; {r['input']} in, {r['output']} out, ₹{r['cost'] * 1000:.2f} per thousand such answers")

server = uvicorn.Server(uvicorn.Config(app(Gateway(two_routes(north, south))), host="127.0.0.1", port=8703, log_level="error", lifespan="off"))
threading.Thread(target=server.run, daemon=True).start()
while not server.started: time.sleep(.02)
client = OpenAI(base_url="http://127.0.0.1:8703/v1", api_key="ours", default_headers={"x-user": "asha"})
for m in ("large", "small"):
    c = client.chat.completions.create(model=m, messages=msgs, max_tokens=12)
    print(f"OpenAI client → gateway → {m}: “{c.choices[0].message.content}” ({c.usage.prompt_tokens} in, {c.usage.completion_tokens} out)")

north.reset(ms=0, token_ms=0)                                     # time only the gateway's own work
def timed(f, n=100): t = time.perf_counter(); [f() for _ in range(n)]; return (time.perf_counter() - t) / n * 1000
direct = httpx.Client()                                            # both sides keep their connections open
d = timed(lambda: direct.post(north.url, json={"model": "north-large", "messages": msgs, "max_tokens": 12}, headers={"authorization": "Bearer key-n"}))
g = timed(lambda: client.chat.completions.create(model="large", messages=msgs, max_tokens=12))
print(f"one request straight to north {d:.1f} ms, through the gateway {g:.1f} ms: the gateway adds {g - d:.1f} ms")
