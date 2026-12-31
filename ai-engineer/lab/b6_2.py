# Purpose: step 2: the whole model. Embedding, blocks of attention and MLP, normalising, output. With a cache, rotary places, shared table for in and out, and starting weights that give the right loss at step 0.
import math, torch
from torch import nn; from torch.nn import functional as F
from dataclasses import dataclass
@dataclass
class Config: V: int = 2048; D: int = 192; L: int = 4; H: int = 6; G: int = 2; T: int = 128; drop: float = .1
def angles(pos, d): f = pos[:, None].float() * 10_000. ** (-torch.arange(0, d, 2) / d); return f.cos(), f.sin()
def turn(x, cs): c, s = (t.to(x.dtype) for t in cs); a, b = x[..., ::2], x[..., 1::2]; return torch.stack([a * c - b * s, a * s + b * c], -1).flatten(-2)
class Attention(nn.Module):
    def __init__(s, c): super().__init__(); s.c, s.d = c, c.D // c.H; s.q, s.kv, s.o = nn.Linear(c.D, c.D, bias=False), nn.Linear(c.D, 2 * c.G * s.d, bias=False), nn.Linear(c.D, c.D, bias=False)
    def forward(s, x, cs, cache=None):
        B, T, D = x.shape; c = s.c; q = s.q(x).view(B, T, c.H, s.d).transpose(1, 2); k, v = (t.view(B, T, c.G, s.d).transpose(1, 2) for t in s.kv(x).chunk(2, -1)); q, k = turn(q, cs), turn(k, cs)
        if cache is not None: k, v = cache.add(k, v)
        k, v = (t.repeat_interleave(c.H // c.G, 1) for t in (k, v)); S = k.shape[2]; M = None if T == 1 else torch.ones(T, S, dtype=torch.bool, device=x.device).tril(S - T); return s.o(F.scaled_dot_product_attention(q, k, v, M, dropout_p=c.drop if s.training else 0.).transpose(1, 2).reshape(B, T, D))
class MLP(nn.Module):          # SwiGLU: one branch is the content, the other the gate
    def __init__(s, c): super().__init__(); h = 32 * round(c.D * 8 / 3 / 32); s.a, s.b, s.o = nn.Linear(c.D, h, bias=False), nn.Linear(c.D, h, bias=False), nn.Linear(h, c.D, bias=False)
    def forward(s, x): return s.o(F.silu(s.a(x)) * s.b(x))
class Block(nn.Module):
    def __init__(s, c): super().__init__(); s.n1, s.n2, s.att, s.mlp, s.drop = nn.RMSNorm(c.D), nn.RMSNorm(c.D), Attention(c), MLP(c), nn.Dropout(c.drop)
    def forward(s, x, cs, cache=None): x = x + s.drop(s.att(s.n1(x), cs, cache)); return x + s.drop(s.mlp(s.n2(x)))          # normalise first, then add on: the motorway stays free
class GPT(nn.Module):
    def __init__(s, c):
        super().__init__(); s.c = c; s.e, s.blocks, s.n, s.out = nn.Embedding(c.V, c.D), nn.ModuleList(Block(c) for _ in range(c.L)), nn.RMSNorm(c.D), nn.Linear(c.D, c.V, bias=False); s.out.weight = s.e.weight          # the same table in and out
        for n, p in s.named_parameters():
            if p.dim() == 2: nn.init.normal_(p, 0, .02 / math.sqrt(2 * c.L) if n.endswith("o.weight") else .02)          # whatever's added to the motorway starts smaller
    def forward(s, t, y=None, cache=None):
        old = cache[0].n if cache else 0; cs = angles(torch.arange(old, old + t.shape[1], device=t.device), s.c.D // s.c.H); x = s.e(t)
        for i, b in enumerate(s.blocks): x = b(x, cs, cache[i] if cache else None)
        z = s.out(s.n(x)); return z if y is None else (z, F.cross_entropy(z.flatten(0, 1), y.flatten()))
if __name__ == "__main__":
    from b5_2 import Shelf
    torch.manual_seed(0); m = GPT(Config()).eval(); t = torch.randint(0, 2048, (4, 128)); y = torch.randint(0, 2048, (4, 128)); n = lambda f: sum(p.numel() for k, p in m.named_parameters() if f in k); L = m(t, y)[1].item(); print(f"{sum(p.numel() for p in m.parameters()):,} numbers: table of words {n('e.weight'):,}, attention {n('att'):,}, MLP {n('mlp'):,}\nloss at step 0: {L:.3f}, expected ln(2048) = {math.log(2048):.3f}")
    with torch.no_grad(): full = m(t); C = [Shelf(4, 2, 128, 32) for _ in range(4)]; r = torch.cat([m(t[:, a:b], cache=C) for a, b in ((0, 50), (50, 57), (57, 58), (58, 128))], 1); z = t.clone(); z[:, 60:] = 0; print(f"checks: with = without a cache {torch.allclose(full, r, atol=1e-4)}, nobody looks ahead {torch.allclose(m(z)[:, :60], full[:, :60], atol=1e-5)}"); m2 = GPT(Config()); [nn.init.normal_(p, 0, 1.) for p in m2.parameters() if p.dim() == 2]; print(f"with starting weights of size 1 instead of 0.02 the loss would begin at {m2.eval()(t, y)[1].item():.0f}")
    print("lines of the model without comments:", sum(bool(l.strip()) for l in open(__file__).read().split('if __name__')[0].splitlines()))
