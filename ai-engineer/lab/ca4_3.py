# Purpose: eight pages have to be fetched within a time budget. For real: a small web server with quick, slow and dead pages; one after the other, all at once and wait for all, all at once with a deadline.
import asyncio, random, time
DELAY = [.12, .18, .25, .31, .4, .9, 2.6, 60.]          # seconds; the last one never answers
async def page(rd, wr):
    i = int((await rd.readline()).split()[1][1:]); 
    try: await asyncio.sleep(DELAY[i]); wr.write(b"HTTP/1.1 200 OK\r\n\r\n" + f"text of page {i}".encode()); await wr.drain()
    except (ConnectionError, asyncio.CancelledError): pass
    wr.close()
async def fetch(port, i, limit=None):
    async def get(): rd, wr = await asyncio.open_connection("127.0.0.1", port); wr.write(f"GET /{i} HTTP/1.1\r\n".encode()); t = await rd.read(); wr.close(); return t.decode().split("\r\n\r\n")[1]
    return await asyncio.wait_for(get(), limit)
async def deadline(port, budget, enough=5):          # stop at the deadline, or as soon as enough good pages are there and 0.5 s have passed
    T = [asyncio.create_task(fetch(port, i)) for i in range(8)]; t0, out = time.time(), []
    while T and (left := budget - (time.time() - t0)) > 0 and not (len(out) >= enough and time.time() - t0 > .5):
        done, rest = await asyncio.wait(T, timeout=min(left, .05), return_when=asyncio.FIRST_COMPLETED); out += [d.result() for d in done]; T = list(rest)
    [x.cancel() for x in T]; return out
async def main():
    s = await asyncio.start_server(page, "127.0.0.1", 0); p = s.sockets[0].getsockname()[1]; R = []
    t = time.time(); n = 0
    for i in range(8):
        try: await fetch(p, i, 3); n += 1
        except asyncio.TimeoutError: pass
    R.append(("one after the other, 3 s limit each", n, time.time() - t)); t = time.time(); r = await asyncio.gather(*(fetch(p, i, 3) for i in range(8)), return_exceptions=True); R.append(("all at once, wait for all", sum(isinstance(x, str) for x in r), time.time() - t))
    for b, e in ((1., 8), (.6, 5)): t = time.time(); r = await deadline(p, b, e); R.append((f"all at once, deadline {b} s" + (", 5 are enough" if e == 5 else ""), len(r), time.time() - t))
    s.close(); return R
if __name__ == "__main__":
    print("way                                    | pages | seconds"); [print(f"{n:38} | {k} of 8 | {t:.1f}") for n, k, t in asyncio.run(main())]
