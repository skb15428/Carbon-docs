# Purpose: streaming with a stop button, for real: a small server sends an answer word by word (server-sent events), 40 clients read, some press stop or close the tab. Does the card notice? Three versions, and we count words written for nobody.
import asyncio, random
WORDS, PAUSE = 200, .002
async def card(state, k):          # stands for the graphics card: writes one word after the other
    for i in range(WORDS):
        if state["stop"]: return
        await asyncio.sleep(PAUSE); state["made"] += 1; yield i, f"w{i}"
async def run(mode, n=40):
    rnd, total, seen, tasks = random.Random(1), [], [], set()
    async def handle(rd, wr):
        await rd.readline(); s = dict(stop=False, made=0, box={}); total.append(s); wr.write(b"HTTP/1.1 200 OK\r\nContent-Type: text/event-stream\r\n\r\n")
        async def produce():
            async for i, w in card(s, 0): s["box"][i] = w
        async def watch(): await rd.read(); s["stop"] = True          # comes back when the client closes the line
        p = asyncio.create_task(produce()); tasks.add(p)
        if mode == "watches the line": q = asyncio.create_task(watch()); tasks.add(q)
        try:
            i = 0
            while i < WORDS:
                if i in s["box"]: wr.write(f"id: {i}\ndata: {s['box'][i]}\n\n".encode()); await wr.drain(); i += 1
                elif p.done(): break
                else: await asyncio.sleep(PAUSE)
        except (ConnectionError, OSError):
            if mode != "doesn't look": s["stop"] = True
        wr.close()
    srv = await asyncio.start_server(handle, "127.0.0.1", 0); port = srv.sockets[0].getsockname()[1]
    async def client(k):
        rd, wr = await asyncio.open_connection("127.0.0.1", port); wr.write(b"GET /chat\r\n"); stop = rnd.randint(10, 80) if k % 3 == 0 else 10**9; n = 0          # every third one stops early
        while line := await rd.readline():
            if line.startswith(b"data"): n += 1
            if n >= stop: break
        seen.append(n); wr.close()
    await asyncio.gather(*(client(k) for k in range(n))); await asyncio.sleep(.7); srv.close(); return sum(s["made"] for s in total), sum(seen)
if __name__ == "__main__":
    print("40 answers of 200 words, every third one stopped early\nserver …             | written | read | for nobody")
    for m in ("doesn't look", "notices when sending", "watches the line"): a, b = asyncio.run(run(m)); print(f"{m:20} | {a:7,} | {b:,} | {(a - b) / a:5.0%}")
    print("\nand every word has a number (id: 57). If the line breaks, the app says “last seen: 57” and gets the rest from the box, without a new calculation")
