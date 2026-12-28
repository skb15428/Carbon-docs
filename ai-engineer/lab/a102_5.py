# Purpose: what's a kernel, and why are many small ones expensive? A kernel is a small program that's started once and then runs on all the data. Starting it costs time. Measured: the same calculation as a million tiny starts, as four medium ones, as one fused one. And a trap when timing: the card gets the order, not the result.
import threading, queue, time, numpy as np
def clock(f, n=5): f(); return min((lambda t: (f(), time.perf_counter() - t)[1])(time.perf_counter()) for _ in range(n))
class Card:          # a card in miniature: takes orders into a queue and works them off by itself; “submit” returns at once
    def __init__(s): s.q = queue.Queue(); threading.Thread(target=s.run, daemon=True).start()
    def run(s):
        while True: f = s.q.get(); f(); s.q.task_done()
    def submit(s, f): s.q.put(f)
    def sync(s): s.q.join()
if __name__ == "__main__":
    n = 2_000_000; r = np.random.default_rng(0); a, b, c = (r.random(n, np.float32) for _ in range(3)); print("a × b + c for 2 million numbers\nnumbers per start | starts    | time")
    for size in (1, 100, 10_000, 2_000_000):
        k = n // size; m = min(k, 20000)          # with very many starts only measure 20,000 and calculate the rest
        def f():
            for i in range(m): s = slice(i * size, (i + 1) * size); a[s] * b[s] + c[s]
        print(f"{size:17,} | {k:9,} | {clock(f, 2) * k / m * 1000:8,.0f} ms")
    big = r.random(30_000_000, np.float32); out = np.empty_like(big); t1 = clock(lambda: np.sqrt(np.abs(big * 2 - 1) + 1), 3); B = 65536
    def fused():          # one pass over the data, in portions that fit into the fast memory
        for i in range(0, len(big), B): x = big[i:i + B]; y = np.multiply(x, 2, out=out[i:i + B]); y -= 1; np.abs(y, out=y); y += 1; np.sqrt(y, out=y)
    t2 = clock(fused, 3); print(f"\nfive steps on 30 million numbers: one after the other through the whole memory {t1 * 1000:.0f} ms, “fused” in portions {t2 * 1000:.0f} ms ({t1 / t2:.1f} times faster)")
    g = Card(); X = r.random((1200, 1200)); t = time.perf_counter(); g.submit(lambda: X @ X); wrong = time.perf_counter() - t; g.sync(); right = time.perf_counter() - t; print(f"\ntiming on a card: without waiting for the result {wrong * 1000:.2f} ms (nonsense), with synchronising {right * 1000:.0f} ms. In PyTorch: torch.cuda.synchronize()")
