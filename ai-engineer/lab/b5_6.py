# Purpose: solution to the exercise: a cache that you can crop and copy: take back words (for speculative decoding), two answers to the same question without reading it twice, and a sliding window for very long texts.
import torch
from b5_3 import RoGQA
class Cache:
    def __init__(s, B, G, N, d, window=False): s.k, s.v, s.n, s.N, s.window = torch.zeros(B, G, N, d), torch.zeros(B, G, N, d), 0, N, window
    def add(s, k, v):
        T = k.shape[2]
        if s.n + T > s.N: raise ValueError("shelf full")
        s.k[:, :, s.n:s.n + T], s.v[:, :, s.n:s.n + T] = k, v; s.n += T; return s.k[:, :, :s.n], s.v[:, :, :s.n]
    def crop(s, n): assert 0 <= n <= s.n; s.n = n          # nothing's deleted: the shelf's simply counted as emptier
    def fork(s, B): c = Cache(1, *s.k.shape[1:]); c.k, c.v, c.n = s.k.repeat_interleave(B, 0), s.v.repeat_interleave(B, 0), s.n; return c
class Ring:          # only the last N words stay: the oldest place is written over. For attention without a mask among the new ones: one word at a time
    def __init__(s, B, G, N, d): s.k, s.v, s.n, s.N = torch.zeros(B, G, N, d), torch.zeros(B, G, N, d), 0, N
    def add(s, k, v): assert k.shape[2] == 1; i = s.n % s.N; s.k[:, :, i:i + 1], s.v[:, :, i:i + 1] = k, v; s.n += 1; m = min(s.n, s.N); return s.k[:, :, :m], s.v[:, :, :m]
class Windowed(RoGQA):
    def forward(s, x, ring): from b5_3 import angles, turn; q, k, v = s.heads(x); cs = angles(torch.tensor([ring.n]), s.d); q, k = turn(q, cs), turn(k, cs); k, v = ring.add(k, v); return s.look(q, k, v, None)          # the order on the shelf doesn't matter: the place is turned into k
if __name__ == "__main__":
    torch.manual_seed(0); m = RoGQA(64, 4, 2).eval(); x = torch.randn(1, 30, 64); f = lambda: Cache(1, 2, 30, 16)
    with torch.no_grad():
        c = f(); m(x[:, :20], c); wrong = m(torch.randn(1, 5, 64), c); c.crop(20); a = m(x[:, 20:], c); assert torch.allclose(a, m(x)[:, 20:], atol=1e-5); print("five words tried, taken back, went on: the same as if nothing had happened")
        c = f(); m(x[:, :20], c); d = c.fork(3); y = torch.randn(3, 1, 64); r = m(y, d); one = torch.cat([m(torch.cat([x[:, :20], y[i:i + 1]], 1))[:, -1:] for i in range(3)]); assert torch.allclose(r, one, atol=1e-5) and c.n == 20; print("one question, three ways of going on: read only once")
        w = Windowed(64, 4, 2).eval(); w.load_state_dict(m.state_dict()); R = Ring(1, 2, 8, 16); out = torch.cat([w(x[:, t:t + 1], R) for t in range(30)], 1); M = torch.ones(30, 30, dtype=torch.bool).tril() & ~torch.ones(30, 30, dtype=torch.bool).tril(-8); from b5_3 import angles, turn; q, k, v = m.heads(x); cs = angles(torch.arange(30), 16); assert torch.allclose(out, m.look(turn(q, cs), turn(k, cs), v, M), atol=1e-5); print("a ring for 8 words, 30 words read: the same as a mask of width 8; memory stays the same however long it gets")
        try: m(x, Cache(1, 2, 10, 16)); raise SystemExit("should have failed")
        except ValueError as e: print("too long:", e)
    print("everything right")
