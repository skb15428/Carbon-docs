# Purpose: a few chefs or thousands of helpers? The same job, multiplying two tables, done one number at a time, by one core with wide registers, and by two cores. Then calculated: which jobs profit from 10,000 helpers, and which don't at all (Amdahl's law)?
import time, numpy as np
from threadpoolctl import threadpool_limits
def one_by_one(A, B): n = len(A); return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
def speed(f, flop, least=.5): f(); t = time.perf_counter(); k = 0; [None for _ in iter(lambda: time.perf_counter() - t < least, False) if (f(), k := k + 1)]; return flop * k / (time.perf_counter() - t)
if __name__ == "__main__":
    r = np.random.default_rng(0); n = 96; A, B = r.random((n, n)).tolist(), r.random((n, n)).tolist(); s1 = speed(lambda: one_by_one(A, B), 2 * n ** 3); N = 1500; X, Y = (r.random((N, N), np.float32) for _ in range(2))
    with threadpool_limits(1): s2 = speed(lambda: X @ Y, 2 * N ** 3, 1.)
    with threadpool_limits(2): s3 = speed(lambda: X @ Y, 2 * N ** 3, 1.)
    print(f"multiplying tables, calculations per second:\n  one number after the other (Python)   {s1 / 1e9:8.3f} billion\n  one core, many numbers at once        {s2 / 1e9:8.0f} billion   ({s2 / s1:,.0f} times)\n  two cores                             {s3 / 1e9:8.0f} billion   ({s3 / s2:.1f} times more)\n  an H100 on paper (FP16)                989,000 billion   ({989e12 / s3:,.0f} times this laptop)")
    print("\n10,000 helpers, but a part of the job can only be done one after the other:\nshare in sequence | speed-up"); [print(f"{s:17.2%} | {1 / (s + (1 - s) / 10000):,.0f} times") for s in (0, .0001, .001, .01, .1, .5)]
    x = r.random(2_000_000).astype(np.float32); t = time.perf_counter(); np.sqrt(x); a = time.perf_counter() - t; t = time.perf_counter(); v = 0.
    for u in x[:200000].tolist(): v = v * .5 + u          # each step needs the one before
    b = (time.perf_counter() - t) * 10; print(f"\n2 million numbers: all at once (square roots) {a * 1000:.0f} ms; one depends on the one before {b * 1000:.0f} ms, no helper can shorten that")
