# Purpose: step 4: the test that has to be there: with and without a cache the same, for every way of cutting the text into portions. Then five planted mistakes. And what 16 bits change.
import torch
from b5_2 import Shelf
from b5_3 import RoGQA, angles, turn
class Buggy(RoGQA):
    def __init__(s, *a, bug=None): super().__init__(*a); s.bug = bug
    def forward(s, x, shelf=None):
        T = x.shape[1]; old = shelf.n if shelf else 0; b = s.bug; p0 = 0 if b == "place 0" else max(old - 1, 0) if b == "place one off" else old; q, k, v = s.heads(x); cs = angles(torch.arange(T) + p0, s.d); q, k = turn(q, cs), turn(k, cs)
        if shelf: k, v = shelf.add(k, v)
        M = torch.ones(T, old + T, dtype=torch.bool).tril(old)
        if b == "no mask for several" and old: M = torch.ones_like(M)
        if b == "mask not moved" and T > 1: M = torch.ones(T, old + T, dtype=torch.bool).tril()
        if b == "repeat, not interleave": B = x.shape[0]; from torch.nn import functional as F; r = s.H // s.G; return s.o(F.scaled_dot_product_attention(q, k.repeat(1, r, 1, 1), v.repeat(1, r, 1, 1), M).transpose(1, 2).reshape(B, T, -1))
        return s.look(q, k, v, M)
def differs(m, cuts, x):          # cuts = how the 24 words are handed over: all at once is the yardstick
    with torch.no_grad(): full = m(x); c = Shelf(x.shape[0], m.G, x.shape[1], m.d); out = []; i = 0; [out.append(m(x[:, i:(i := i + n)], c)) for n in cuts]; return (torch.cat(out, 1) - full).abs().max().item()
if __name__ == "__main__":
    torch.manual_seed(0); x = torch.randn(2, 24, 64); plans = {"24 × 1": [1] * 24, "16 + 8 × 1": [16] + [1] * 8, "10 + 9 + 5": [10, 9, 5]}; print(f"{'':26}" + "".join(f"{n:>14}" for n in plans) + f"{'original':>14}")
    good = None
    for b in (None, "place 0", "place one off", "no mask for several", "mask not moved", "repeat, not interleave"):
        torch.manual_seed(1); m = Buggy(64, 4, 2, bug=b).eval(); good = good if good is not None else m(x).detach(); r = [differs(m, p, x) for p in plans.values()] + [(m(x) - good).abs().max().item()]; print(f"{b or '(right)':26}" + "".join(f"{'ok' if e < 1e-5 else 'NOTICED':>14}" for e in r))
    print("\n(original = compared with the right version, without a cache. The cache test can't see a mistake that's in both)"); torch.manual_seed(1); m = Buggy(64, 4, 2).eval()
    for t in (torch.float32, torch.bfloat16):
        n = m.to(t); y = x.to(t); 
        with torch.no_grad(): full = n(y); c = Shelf(2, 2, 24, 16); c.k, c.v = c.k.to(t), c.v.to(t); d = torch.cat([n(y[:, i:i + 1], c) for i in range(24)], 1); print(f"{str(t)[6:]:9} largest difference {(d - full).abs().max():.0e} with answers of size {full.abs().max():.1f}")
