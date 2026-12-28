# paint.py: picture generators in miniature (16 × 16 pixels, one shape in one colour), trained on a laptop in a few minutes. Diffusion and flow matching, U-Net and transformer, with a label, and a judge that looks at the results. Used by page 101. Trained weights are kept on disk.
import math, os, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from lab import DIR
from pics import COLOURS, SHAPES, one, tensor
torch.set_num_threads(2); NAMES = [f"{c} {s}" for s in SHAPES for c in COLOURS]; NONE = 16          # label 16: “no description”
def data(n, seed, size=16): r = np.random.default_rng(seed); I = [one(r, size, r=int(r.integers(size // 4, size * 5 // 16 + 1))) for _ in range(n)]; return tensor([i for i, *_ in I]), torch.tensor([SHAPES.index(s) * 4 + list(COLOURS).index(c) for _, s, c in I])
def wave(t, d=64): f = torch.exp(-math.log(1000) * torch.arange(d // 2) / (d // 2)); a = t[:, None] * 1000 * f[None]; return torch.cat([a.sin(), a.cos()], 1)          # the point in time as 64 numbers
class Block(nn.Module):
    def __init__(s, a, b, e=128): super().__init__(); s.n1, s.c1 = nn.GroupNorm(8, a), nn.Conv2d(a, b, 3, padding=1); s.e = nn.Linear(e, b); s.n2, s.c2 = nn.GroupNorm(8, b), nn.Conv2d(b, b, 3, padding=1); s.skip = nn.Conv2d(a, b, 1) if a != b else nn.Identity()
    def forward(s, x, e): h = s.c1(F.silu(s.n1(x))) + s.e(e)[:, :, None, None]; return s.skip(x) + s.c2(F.silu(s.n2(h)))
class UNet(nn.Module):          # down, across, up again, with bridges between the levels
    def __init__(s, w=32, ch=3, extra=0):
        super().__init__(); s.label = nn.Embedding(17, 128); s.time = nn.Sequential(nn.Linear(64, 128), nn.SiLU(), nn.Linear(128, 128)); s.i = nn.Conv2d(ch + extra, w, 3, padding=1); s.d1, s.d2 = Block(w, w), Block(w, 2 * w); s.m1, s.m2 = Block(2 * w, 2 * w), Block(2 * w, 2 * w); s.u2, s.u1 = Block(4 * w, w), Block(2 * w, w); s.o = nn.Conv2d(w, ch, 3, padding=1)
    def forward(s, x, t, y): e = F.silu(s.time(wave(t)) + s.label(y)); a = s.d1(s.i(x), e); b = s.d2(F.avg_pool2d(a, 2), e); m = s.m2(s.m1(F.avg_pool2d(b, 2), e), e); u = s.u2(torch.cat([F.interpolate(m, scale_factor=2), b], 1), e); return s.o(F.silu(s.u1(torch.cat([F.interpolate(u, scale_factor=2), a], 1), e)))
class DiT(nn.Module):          # the same job with a transformer: pieces of 2 × 2 pixels as tokens; time and label turn the screws of every layer
    def __init__(s, d=96, layers=4, p=2, size=16, ch=3):
        super().__init__(); s.p, s.n, s.ch = p, size // p, ch; s.i = nn.Linear(ch * p * p, d); s.place = nn.Parameter(torch.randn(1, s.n ** 2, d) * .02); s.label = nn.Embedding(17, d); s.time = nn.Sequential(nn.Linear(64, d), nn.SiLU(), nn.Linear(d, d)); s.o = nn.Linear(d, ch * p * p); nn.init.zeros_(s.o.weight)
        s.L = nn.ModuleList([nn.ModuleDict(dict(n1=nn.LayerNorm(d, elementwise_affine=False), a=nn.MultiheadAttention(d, 4, batch_first=True), n2=nn.LayerNorm(d, elementwise_affine=False), f1=nn.Linear(d, 4 * d), f2=nn.Linear(4 * d, d), screw=nn.Linear(d, 6 * d))) for _ in range(layers)]); [nn.init.zeros_(l["screw"].weight) for l in s.L]; [nn.init.zeros_(l["screw"].bias) for l in s.L]
    def forward(s, x, t, y):
        from a98_1 import patches
        b, n, p = len(x), s.n, s.p; h = s.i(patches(x, p)) + s.place; e = F.silu(s.time(wave(t)) + s.label(y))
        for l in s.L: s1, k1, g1, s2, k2, g2 = l["screw"](e)[:, None].chunk(6, -1); z = l["n1"](h) * (1 + k1) + s1; h = h + g1 * l["a"](z, z, z, need_weights=False)[0]; z = l["n2"](h) * (1 + k2) + s2; h = h + g2 * l["f2"](F.gelu(l["f1"](z)))
        return s.o(h).reshape(b, n, n, s.ch, p, p).permute(0, 3, 1, 4, 2, 5).reshape(b, s.ch, n * p, n * p)
sig = lambda t: torch.cos(t * math.pi / 2) ** 2          # diffusion: share of the picture that's left at time t (0: picture, 1: noise)
def mix(x, e, t, kind): t = t[:, None, None, None]; return (sig(t).sqrt() * x + (1 - sig(t)).sqrt() * e, e) if kind == "diffusion" else ((1 - t) * x + t * e, e - x)          # (mixture, what the network should name)
def train(net, X, Y, kind="diffusion", steps=3000, B=64, lr=2e-3, params=None, extra=None, name=None, drop=.15):
    f = name and f"{DIR}/cache/paint-{name}.pt"
    if f and os.path.exists(f): net.load_state_dict(torch.load(f)); return net.eval()
    P = list(params or net.parameters()); o = torch.optim.AdamW(P, lr); torch.manual_seed(0)
    for i in range(steps):
        j = torch.randint(0, len(X), (B,)); x, y = X[j], Y[j].clone(); y[torch.rand(B) < drop] = NONE; e = torch.randn_like(x); t = torch.rand(B) * .98 + .01; z, goal = mix(x, e, t, kind); z = torch.cat([z, extra[j]], 1) if extra is not None else z
        F.mse_loss(net(z, t, y), goal).backward(); nn.utils.clip_grad_norm_(P, 1.); o.step(); o.zero_grad(); [g.__setitem__("lr", lr * (1 - i / steps)) for g in o.param_groups]
    if f: torch.save(net.state_dict(), f)
    return net.eval()
@torch.no_grad()
def sample(net, y, kind="diffusion", steps=30, guide=1., seed=0, size=16, ch=3, extra=None):          # from pure noise, step by step, back to a picture; guide: how strongly to follow the label
    g = torch.Generator().manual_seed(seed); x = torch.randn(len(y), ch, size, size, generator=g); T = torch.linspace(.995, 0., steps + 1); f = lambda z, t, y: net(torch.cat([z, extra], 1) if extra is not None else z, t, y)
    for a, b in zip(T, T[1:]):
        t = a.repeat(len(y)); v = f(x, t, y)
        if guide != 1.: v0 = f(x, t, torch.full_like(y, NONE)); v = v0 + guide * (v - v0)
        if kind == "flow": x = x + (b - a) * v
        else: x0 = ((x - (1 - sig(a)).sqrt() * v) / sig(a).sqrt()).clamp(-1.1, 1.1) if ch == 3 else (x - (1 - sig(a)).sqrt() * v) / sig(a).sqrt(); e = (x - sig(a).sqrt() * x0) / (1 - sig(a)).sqrt(); x = sig(b).sqrt() * x0 + (1 - sig(b)).sqrt() * e
    return x
_j = {}
def judge():          # a normal recogniser that has seen thousands of real pictures
    if "j" not in _j:
        n = nn.Sequential(nn.Conv2d(3, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2), nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2), nn.Flatten(), nn.Linear(1024, 16)); f = f"{DIR}/cache/paint-judge.pt"
        if os.path.exists(f): n.load_state_dict(torch.load(f))
        else:
            X, Y = data(6000, 99); o = torch.optim.AdamW(n.parameters(), 2e-3); torch.manual_seed(0)
            with torch.enable_grad():
                for i in range(700): j = torch.randint(0, 6000, (128,)); F.cross_entropy(n(X[j] + .15 * torch.randn_like(X[j])), Y[j]).backward(); o.step(); o.zero_grad()
            torch.save(n.state_dict(), f)
        _j["j"] = n.eval()
    return _j["j"]
PAL = torch.tensor([[245, 245, 245], *COLOURS.values()], dtype=torch.float32) / 127.5 - 1
@torch.no_grad()
def look(x, y): p = judge()(x).argmax(1); d = (x.permute(0, 2, 3, 1)[..., None, :] - PAL).abs().amax(-1).amin(-1); return dict(right=float((p == y).float().mean()), clean=float((d < .25).float().mean()), variety=float(x.std(0).mean()))          # right: is it what was ordered? clean: share of pixels that are really paper or colour; variety: how different are the pictures from each other?
def show(x, wide=16): v = ((x.mean(0) + 1) / 2).clamp(0, 1); return "\n".join("".join(" .:-=+*#%@"[int((1 - float(c)) * 9.99)] * 2 for c in r) for r in v)
size = lambda m: sum(p.numel() for p in m.parameters())
