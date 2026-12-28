# Purpose: many shards, many copies: why is the slowest one what counts? Simulates questions that have to go to all shards, with 1% slow answers, and the trick of asking a second copy after a short wait.
import numpy as np
rng = np.random.default_rng(0); R = 200_000
def answer(n): slow = rng.random((R, n)) < .01; return np.where(slow, rng.uniform(60, 200, (R, n)), rng.gamma(9, .6, (R, n)))                       # normally about 5 ms, one in a hundred 60 to 200 ms
print("shards | median | p95 | p99   | questions with a slow part || with a second try after 12 ms: median | p95 | p99 | extra load")
for n in (1, 4, 16, 64):
    a = answer(n); total = a.max(1); b = answer(n); hedged = np.where(a > 12, np.minimum(a, 12 + b), a); h = hedged.max(1)
    print(f"{n:6} | {np.median(total):4.0f} ms | {np.quantile(total, .95):3.0f} | {np.quantile(total, .99):3.0f} ms | {(total > 60).mean():22.0%}     || {np.median(h):36.0f} ms | {np.quantile(h, .95):3.0f} | {np.quantile(h, .99):3.0f} | {(a > 12).mean():.0%}")
k, n = 10, 16; scores = rng.random((n, 1000)); each = [np.sort(s)[::-1][:k] for s in scores]; print(f"merging: the best {k} from each of the {n} shards contain the true best {k}: {np.allclose(np.sort(np.concatenate(each))[::-1][:k], np.sort(scores.ravel())[::-1][:k])}")
