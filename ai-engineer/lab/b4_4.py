# Purpose: step 4: seven checks that every attention has to pass. They need no training and no original to compare with. Then they're let loose on seven planted mistakes.
import math, torch
from torch import nn
from b4_1 import causal
from b4_2 import join, split
class Attn(nn.Module):          # the right one, with switches for planting a mistake
    def __init__(s, D, H, bug=None): super().__init__(); s.H, s.bug = H, bug; s.qkv, s.out = nn.Linear(D, 3 * D, bias=False), nn.Linear(D, D, bias=False)
    def forward(s, x, pad=None):          # pad: (B, T), True = a real word
        B, T, D = x.shape; b = s.bug; f = (lambda t: t.reshape(B, s.H, T, D // s.H)) if b == "view" else (lambda t: split(t, s.H)); q, k, v = map(f, s.qkv(x).chunk(3, -1)); S = q @ k.transpose(-2, -1); S = S / (1 if b == "no √d" else math.sqrt(D // s.H)); M = causal(T)[None, None]
        if b == "mask upside down": M = M.transpose(-2, -1)
        if pad is not None: M = M & (pad[:, None, None] if b != "pad on rows" else pad[:, None, :, None])
        if b == "mask with 0": W = S.masked_fill(~M, 0.).softmax(-1)
        elif b == "mask after softmax": W = S.softmax(-1) * M
        else: W = S.masked_fill(~M, -1e9).softmax(-2 if b == "wrong axis" else -1)
        s.w = W; y = W @ v; return s.out(y.reshape(B, T, D) if b == "view" else join(y))
def checks(m, D=32, T=9):
    torch.manual_seed(1); x = torch.randn(3, T, D); y = m(x); ok = {}; same = lambda a, b: torch.allclose(a, b, atol=1e-4)
    ok["shape"] = y.shape == x.shape; r = m.w.sum(-1); ok["rows = 1"] = same(r, torch.ones_like(r))
    z = x.clone(); z[:, 5:] = torch.randn(3, T - 5, D); ok["no future"] = same(m(z)[:, :5], y[:, :5]); z = x.clone(); z[:, 0] += 3; ok["sees past"] = not same(m(z)[:, -1], y[:, -1])
    ok["batch apart"] = same(m(x[1:2]), y[1:2]); ok["cut short"] = same(m(x[:, :4]), y[:, :4])
    L = torch.cat([torch.zeros(3, 2, D) + 5, x], 1); lp = torch.cat([torch.zeros(3, 2, dtype=torch.bool), torch.ones(3, T, dtype=torch.bool)], 1); ok["filler ignored"] = same(m(L, lp)[:, 2:], y)
    q = torch.randn(1, 64, 512); big = type(m)(512, 1, m.bug); big.qkv.weight.data.normal_(0, 1 / 512 ** .5); big(q); ok["not too sure"] = big.w[0, 0, -1].max() < .5; return ok
if __name__ == "__main__":
    bugs = [None, "view", "no √d", "mask upside down", "pad on rows", "mask with 0", "mask after softmax", "wrong axis"]; torch.manual_seed(0); R = {b: checks(Attn(32, 4, b)) for b in bugs}; names = list(R[None]); print(f"{'':20}" + "".join(f"{n:>15}" for n in names))
    for b in bugs: print(f"{b or '(right)':20}" + "".join(f"{'ok' if R[b][n] else 'NOTICED':>15}" for n in names))
    assert all(R[None].values()) and all(not all(R[b].values()) for b in bugs[1:]); print("\nmistakes that the shape alone would have noticed:", sum(not R[b]["shape"] for b in bugs[1:]), "of 7")
