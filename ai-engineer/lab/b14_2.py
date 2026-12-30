# Purpose: step 2: the same server three ways: in the same process (tests), as a child process over stdin/stdout (desktop apps), and as a web service over HTTP (shared). How long starting takes, and each call.
import asyncio, os, subprocess, sys, time
from mcp import Client, StdioServerParameters
import b14_1
Q = ["How long can I send a mixer back?", "Is delivery to Ladakh free?", "What does E2 mean on the MX-410?", "When is the service centre in Nagpur open?", "Can I pay with UPI?"] * 10
async def measure(target, name):
    t = time.perf_counter()
    async with Client(target) as c:
        up = time.perf_counter() - t; await c.call_tool("search_handbook", {"question": "warm up"}); t = time.perf_counter()
        for q in Q: await c.call_tool("search_handbook", {"question": q})
        each = (time.perf_counter() - t) / len(Q)
    print(f"{name:34} connecting {up * 1000:6.0f} ms   per call {each * 1000:5.1f} ms")
async def main():
    env = dict(os.environ); await measure(b14_1.hb, "in the same process")
    await measure(StdioServerParameters(command=sys.executable, args=[b14_1.__file__, "serve"], env=env), "child process, stdin/stdout")
    P = subprocess.Popen([sys.executable, b14_1.__file__, "http", "8790"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(200):
            try: await measure("http://127.0.0.1:8790/mcp", "web service, HTTP"); break
            except Exception: await asyncio.sleep(.25)
    finally: P.terminate()
asyncio.run(main())
