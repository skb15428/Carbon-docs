# Purpose: an expensive card waiting for a cheap disk. We feed a “card” that needs 20 ms per step from slow sources: one after the other, prepared in advance by helpers, and from a finished file of numbers. How much of the time does it work?
import os, queue, tempfile, threading, time, numpy as np
from lab import DIR
from tune import TOK
from spec import corpus
CARD, STEPS, B, T = .020, 40, 32, 128
def text(i): import sysconfig, glob; f = FILES[i % len(FILES)]; time.sleep(.0012); return open(f, encoding="utf8", errors="ignore").read(3000)          # 1.2 ms: a small file from a network drive
def raw(s): ids = [TOK.encode(text(s * B + k)).ids[:T] for k in range(B)]; x = np.zeros((B, T), np.int32); [x.__setitem__((i, slice(0, len(r))), r) for i, r in enumerate(ids)]; return x
def feed(get):          # returns the share of the time in which the card works
    t = time.time(); w = 0
    for s in range(STEPS): get(s); time.sleep(CARD); w += CARD
    return w / (time.time() - t), (time.time() - t) / STEPS
def ahead(f, helpers, depth=8):
    out, todo, lock = {}, iter(range(STEPS)), threading.Lock(); room, have = threading.Semaphore(depth), threading.Condition()
    def work():
        while True:
            room.acquire()
            with lock: s = next(todo, None)
            if s is None: return
            x = f(s)
            with have: out[s] = x; have.notify_all()
    [threading.Thread(target=work, daemon=True).start() for _ in range(helpers)]
    def get(s):
        with have: have.wait_for(lambda: s in out); x = out.pop(s)
        room.release(); return x
    return get
if __name__ == "__main__":
    import glob, sysconfig; FILES = sorted(glob.glob(sysconfig.get_paths()["stdlib"] + "/*.py"))[:160]; print("source of the data                              | card works | per step")
    for n, g in (("small files, one after the other", raw), ("1 helper prepares in advance", ahead(raw, 1)), ("4 helpers", ahead(raw, 4))): u, p = feed(g); print(f"{n:47} | {u:10.0%} | {p * 1000:.0f} ms")
    with tempfile.TemporaryDirectory() as d:
        f = f"{d}/ids.bin"; corpus()[1].numpy().astype(np.uint16).tofile(f); M = np.memmap(f, np.uint16, "r"); r = np.random.default_rng(0); u, p = feed(lambda s: np.stack([M[j:j + T] for j in r.integers(0, len(M) - T, B)]).astype(np.int64)); print(f"{'one finished file of numbers (memory-mapped)':47} | {u:10.0%} | {p * 1000:.0f} ms   ({os.path.getsize(f) / 1e6:.1f} MB for {len(M):,} tokens, 2 bytes each)")
    print(f"\nwhat waiting costs: 64 cards at ₹359 an hour, 30% waiting = ₹{.3 * 64 * 359 * 24:,.0f} a day")
