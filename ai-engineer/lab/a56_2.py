# Purpose: how long does it take to look at everything? Exact search over 10,000 to 1 million vectors, as a loop in Python, with numpy, and with 1 byte per number. Then extrapolated to 10 and 100 million.
import time, numpy as np
rng = np.random.default_rng(0); D = 384; X = rng.normal(size=(1_000_000, D)).astype(np.float32); X /= np.linalg.norm(X, axis=1, keepdims=True); q = X[7] + .02 * rng.normal(size=D).astype(np.float32)
B, qb = np.clip(X * 127 * 5, -127, 127).astype(np.int8), np.clip(q * 127 * 5, -127, 127).astype(np.int8)                                  # one byte per number
def ms(f, n=5): t = []; [t.append((lambda s: (f(), time.perf_counter() - s)[1])(time.perf_counter())) for _ in range(n)]; return sorted(t)[n // 2] * 1000
t = time.perf_counter(); best = max(range(1000), key=lambda i: sum(a * b for a, b in zip(X[i].tolist(), q.tolist()))); loop = (time.perf_counter() - t) * 1000
print(f"Python loop: {loop:.0f} ms for 1,000 vectors, so {loop:.0f} seconds for a million (and that for a single question)")
per = {}
for n in (10_000, 100_000, 1_000_000): a = ms(lambda: np.argpartition(-(X[:n] @ q), 10)[:10]); per[n] = a; print(f"numpy: {n:9,} vectors × {D} numbers: {a:7.1f} ms per question, {n * D * 4 / 1e9:.2f} GB read")
rate = 1e6 * D * 4 / per[1_000_000] * 1000 / 1e9; print(f"that's {rate:.0f} GB per second: the memory is the limit, not the calculating")
for n, d in ((10e6, 1024), (100e6, 1024)): print(f"{n / 1e6:4.0f} million × {d} numbers = {n * d * 4 / 1e9:4.0f} GB: {n * d * 4 / 1e9 / rate:5.1f} s per question here, {n * d * 4 / 1e9 / 200 * 1000:6.0f} ms on a server with 200 GB/s, {n * d * 4 / 1e9 / 3350 * 1000:5.0f} ms on an H100")
