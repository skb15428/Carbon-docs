# Purpose: step 2: the cache. The labels and contents of what's been read are kept, only the new word is calculated. Two ways to keep them: glue on (simple), or a fixed shelf (fast). And what that saves.
import time, torch
from b5_1 import GQA
class Shelf:          # space for N words is reserved at once; nothing's copied afterwards
    def __init__(s, B, G, N, d): s.k, s.v, s.n = torch.zeros(B, G, N, d), torch.zeros(B, G, N, d), 0
    def add(s, k, v):
        a, b = s.n, s.n + k.shape[2]
        if b > s.k.shape[2]: raise ValueError(f"shelf full: {b} words, space for {s.k.shape[2]}")
        s.k[:, :, a:b], s.v[:, :, a:b] = k, v; s.n = b; return s.k[:, :, :b], s.v[:, :, :b]
def step(m, x, shelf):          # x: only the new words (at first the whole question, then one at a time)
    q, k, v = m.heads(x); old = shelf.n; k, v = shelf.add(k, v); T, S = x.shape[1], k.shape[2]; return m.look(q, k, v, torch.ones(T, S, dtype=torch.bool).tril(old))          # row i may see the old ones plus itself: the diagonal's moved by "old"
if __name__ == "__main__":
    torch.manual_seed(0); m = GQA(256, 8, 2).eval(); x = torch.randn(1, 600, 256)
    with torch.no_grad():
        print("mask when 3 words are known and 2 new ones come:"); [print("   ", r) for r in torch.ones(2, 5, dtype=torch.int).tril(3).tolist()]
        def without(n):          # every new word: everything from the beginning
            for t in range(500, 500 + n): y = m(x[:, :t + 1])[:, -1]
            return y
        def with_(n):
            c = Shelf(1, 2, 600, 32); step(m, x[:, :500], c)
            for t in range(500, 500 + n): y = step(m, x[:, t:t + 1], c)[:, -1]
            return y
        without(2); with_(2); T = {}
        for name, f in (("without", without), ("with", with_)): t = time.perf_counter(); T[name] = f(100), time.perf_counter() - t
        print(f"\n500 words read, 100 written, one layer: without a cache {T['without'][1] * 1000:.0f} ms, with {T['with'][1] * 1000:.0f} ms = {T['without'][1] / T['with'][1]:.0f} times as fast; the same answer: {torch.allclose(T['without'][0], T['with'][0], atol=1e-5)}")
        print("words calculated in total for 500 + 100:", sum(range(501, 601)), "or", 500 + 100)
        k = torch.randn(8, 4, 1, 64); t = time.perf_counter(); a = k
        for _ in range(3000): a = torch.cat([a, k], 2)
        t1 = time.perf_counter() - t; t = time.perf_counter(); b = Shelf(8, 4, 3001, 64); b.add(k, k)
        for _ in range(3000): b.add(k, k)
        t2 = time.perf_counter() - t; print(f"adding 3,000 words: glued on every time {t1 * 1000:.0f} ms, written on the shelf {t2 * 1000:.0f} ms; same content: {torch.equal(a, b.k)}")
