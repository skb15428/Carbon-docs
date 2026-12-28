# Purpose: is the calculator waiting for the memory? Measures on this computer how fast memory delivers and how fast it calculates; then the same with jobs that do a lot or a little with each number. Below a certain border only the memory counts. And that's exactly where writing with a language model lies.
import time, numpy as np
from threadpoolctl import threadpool_limits
def best(f, n=7): f(); return min((lambda t: (f(), time.perf_counter() - t)[1])(time.perf_counter()) for _ in range(n))
if __name__ == "__main__":
    a = np.ones(60_000_000, np.float32); b = np.empty_like(a); mem = 2 * a.nbytes / best(lambda: np.copyto(b, a)); r = np.random.default_rng(0); X = r.random((1500, 1500), np.float32); peak = 2 * 1500 ** 3 / best(lambda: X @ X, 4)
    print(f"this computer: memory {mem / 1e9:.0f} GB/s, calculating {peak / 1e9:.0f} billion a second → {peak / mem:.0f} calculations per byte, otherwise it's waiting\n\nkind of job                                  | calculations per byte | reached | of the maximum")
    M = r.random((8000, 6000), np.float32); v = r.random(6000, np.float32); V = r.random((6000, 32), np.float32); W = r.random((6000, 512), np.float32)
    for n, x in (("1 column (writing: 1 token at a time)", v), ("32 columns (32 people at once)", V), ("512 columns (reading: 512 tokens at once)", W)): k = 1 if x.ndim == 1 else x.shape[1]; s = 2 * M.size * k / best(lambda: M @ x, 5); print(f"table × {n:41} | {2 * k / 4:21,.1f} | {s / 1e9:4.0f} bn | {s / peak:.0%}")
    print("\non paper: calculations per byte before the memory stops being the brake"); [print(f"  {n:22} {f:6,} TFLOPS (FP8), {m:5.2f} TB/s → {f / m:,.0f}") for n, f, m in (("H100", 1979, 3.35), ("H200", 1979, 4.8), ("B200", 5000, 8.0))]
    print("  one token at a time with FP8 weights: 2 calculations per byte. So the calculator is idle for more than 99% of the time")
