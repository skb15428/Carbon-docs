# Purpose: the index lies on 40 servers. A question goes to all of them and has to wait for the slowest. How slow is that, and what helps? 200,000 questions, each server is slow in 1% of the cases.
import numpy as np
r = np.random.default_rng(0)
def one(shape): return np.where(r.random(shape) < .01, r.gamma(4, 60, shape), r.gamma(9, 1.6, shape))          # milliseconds: usually 14, sometimes 240
def ask(shards, spare=None, n=100_000): t = one((n, shards)); t = t if spare is None else np.minimum(t, spare + one((n, shards))); return np.percentile(t.max(1), (50, 99))          # spare: after so many ms the copy is asked as well
if __name__ == "__main__":
    print("shards asked            | middle | p99"); [print(f"{n:23} | {a:4.0f} ms | {b:.0f} ms") for n, (a, b) in {"1": ask(1), "10": ask(10), "40 (all)": ask(40), "40, copy after 30 ms": ask(40, 30), "4 (split by department)": ask(4), "4, copy after 30 ms": ask(4, 30)}.items()]
    print(f"\nshare of questions with at least one slow server: 1: 1%, 10: {1 - .99 ** 10:.0%}, 40: {1 - .99 ** 40:.0%}. The copy costs {(one(10**6) > 30).mean():.1%} more requests")
