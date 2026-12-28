# Purpose: somebody uploads a file of 200 MB. Read it whole, or piece by piece onto the disk? The memory of the server process, really measured. And what has to be checked before anything touches the file?
import asyncio, hashlib, multiprocessing as mp, os, tempfile, threading, time, httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
KIND = {b"%PDF-": "pdf", b"\x89PNG": "png", b"PK\x03\x04": "docx/xlsx/zip", b"\xff\xd8\xff": "jpg"}; LIMIT = 300_000_000
def rss(): return int(open("/proc/self/statm").read().split()[1]) * 4096 / 1e6
def server(q):
    app = FastAPI(); peak = [0.]; threading.Thread(target=lambda: [(peak.__setitem__(0, max(peak[0], rss())), time.sleep(.005)) for _ in iter(int, 1)], daemon=True).start()
    @app.post("/whole")
    async def whole(req: Request): b = await req.body(); return {"size": len(b), "sha": hashlib.sha256(b).hexdigest()[:8]}
    @app.post("/pieces")
    async def pieces(req: Request):
        n, h, first = 0, hashlib.sha256(), b""
        with tempfile.NamedTemporaryFile(dir=".") as f:
            async for c in req.stream():
                first = first or c[:8]; n += len(c)
                if n == len(c) and not any(first.startswith(k) for k in KIND): return JSONResponse({"error": "only pdf, png, jpg, docx"}, 415)          # looks at the beginning of the file, not at its name
                if n > LIMIT: return JSONResponse({"error": "too large"}, 413)
                h.update(c); f.write(c)
        return {"size": n, "sha": h.hexdigest()[:8]}
    @app.get("/peak")
    async def p(): x = peak[0]; await asyncio.sleep(.05); peak[0] = rss(); return x
    from provider import serve; q.put(serve(app)); time.sleep(120)
def data(mb, head=b"%PDF-1.7"):
    yield head
    for _ in range(mb): yield os.urandom(1_000_000)
if __name__ == "__main__":
    q = mp.Queue(); p = mp.Process(target=server, args=(q,), daemon=True); p.start(); url = q.get()
    with httpx.Client(timeout=120) as h:
        base = h.get(url + "/peak").json(); print(f"server before: {base:.0f} MB\nway                       | highest memory while uploading 200 MB")
        for w, n in (("pieces", "piece by piece onto disk"), ("whole", "all of it into memory")): h.get(url + "/peak"); a = h.post(f"{url}/{w}", content=data(200)).json(); x = h.get(url + "/peak").json(); print(f"{n:25} | {x:.0f} MB (+{x - base:.0f})")
        print("\n“invoice.pdf” that's really a program:", end=" ")
        try: r = h.post(url + "/pieces", content=data(3, b"MZ\x90\x00abcd")); print(r.status_code, r.json()["error"])
        except httpx.HTTPError: print("refused, connection closed")
    p.kill()
