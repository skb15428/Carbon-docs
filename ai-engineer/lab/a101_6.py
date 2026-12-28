# Purpose: adapting a finished picture model. LoRA: teach it a new thing (a ring) with 40 pictures, by training only a few small extra matrices. ControlNet: give it a sketch, so that the shape stands exactly where you want it, without touching the finished model.
import copy, cv2, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from paint import NONE, UNet, data, look, sample, size, train
from pics import COLOURS, paper, tensor
class LoRA(nn.Module):          # the old layer stays, beside it a narrow detour: down to r channels and up again
    def __init__(s, old, r=4): super().__init__(); s.old = old; s.a = nn.Conv2d(old.in_channels, r, 3, padding=1, bias=False); s.b = nn.Conv2d(r, old.out_channels, 1, bias=False); nn.init.zeros_(s.b.weight)
    def forward(s, x): return s.old(x) + s.b(s.a(x))
def rings(n, seed): r = np.random.default_rng(seed); I = []; [(i := paper(16), q := int(r.integers(4, 6)), cv2.circle(i, tuple(int(v) for v in r.integers(q + 1, 15 - q, 2)), q, list(COLOURS.values())[r.integers(4)], 2, cv2.LINE_AA), I.append(i)) for _ in range(n)]; return tensor(I)
def is_ring(x):          # hollow: background colour in the middle of the shape, colour around it
    ok = []
    for p in ((x.permute(0, 2, 3, 1).numpy() + 1) * 127.5): m = np.abs(p - 245).max(-1) > 60; ys, xs = np.nonzero(m); ok.append(len(ys) > 12 and not m[int(round(ys.mean())), int(round(xs.mean()))] and m.any(0).sum() >= 6 and m.any(1).sum() >= 6)
    return float(np.mean(ok))
class Control(nn.Module):          # a copy of the first half reads the sketch; its results are added through layers that start at zero
    def __init__(s, base): super().__init__(); s.base = base; s.i, s.d1, s.d2, s.m1, s.m2 = (copy.deepcopy(getattr(base, k)) for k in ("i", "d1", "d2", "m1", "m2")); s.hint = nn.Sequential(nn.Conv2d(1, 32, 3, padding=1), nn.SiLU(), nn.Conv2d(32, 32, 3, padding=1)); s.z = nn.ModuleList([nn.Conv2d(c, c, 1) for c in (32, 64, 64)]); [nn.init.zeros_(p) for p in s.z.parameters()]; [p.requires_grad_(False) for p in base.parameters()]
    def forward(s, x, t, y):
        from paint import wave
        x, h = x[:, :3], x[:, 3:]; b = s.base; e = F.silu(b.time(wave(t)) + b.label(y)); a = b.d1(b.i(x), e); c = b.d2(F.avg_pool2d(a, 2), e); m = b.m2(b.m1(F.avg_pool2d(c, 2), e), e); ca = s.d1(s.i(x) + s.hint(h), e); cc = s.d2(F.avg_pool2d(ca, 2), e); cm = s.m2(s.m1(F.avg_pool2d(cc, 2), e), e)
        a, c, m = a + s.z[0](ca), c + s.z[1](cc), m + s.z[2](cm); u = b.u2(torch.cat([F.interpolate(m, scale_factor=2), c], 1), e); return b.o(F.silu(b.u1(torch.cat([F.interpolate(u, scale_factor=2), a], 1), e)))
def outline(X): m = ((X - 245 / 127.5 + 1).abs().amax(1, keepdim=True) > .5).float(); return m - (F.avg_pool2d(m, 3, 1, 1) > .99).float()          # sketch: only the edge of the shape
def centre(X): m = ((X - 245 / 127.5 + 1).abs().amax(1) > .5).float() + 1e-6; g = torch.arange(16.); return torch.stack([(m.sum(1) * g).sum(1) / m.sum((1, 2)), (m.sum(2) * g).sum(1) / m.sum((1, 2))], 1)
if __name__ == "__main__":
    X, Y = data(8000, 0); base = train(UNet(), X, Y, name="unet"); y = torch.arange(16).repeat(8); print(f"finished model: {size(base):,} numbers, orders right {look(sample(base, y, steps=20, guide=2.), y)['right']:.0%}, rings {is_ring(sample(base, torch.full((64,), NONE), steps=20)):.0%}")
    net = copy.deepcopy(base); [p.requires_grad_(False) for p in net.parameters()]; L = []
    for blk in (net.d1, net.d2, net.m1, net.m2, net.u2, net.u1):
        for k in ("c1", "c2"): l = LoRA(getattr(blk, k)); setattr(blk, k, l); L += [l.a, l.b]
    P = [p for l in L for p in l.parameters()]; train(net, rings(40, 0), torch.full((40,), NONE), steps=600, lr=2e-3, params=P); print(f"\nLoRA: 40 pictures of rings, {sum(p.numel() for p in P):,} trained numbers = {sum(p.numel() for p in P) / size(base):.0%}\n  with LoRA: rings {is_ring(sample(net, torch.full((64,), NONE), steps=20)):.0%}; other orders still right {look(sample(net, y, steps=20, guide=2.), y)['right']:.0%}"); [setattr(b, k, getattr(b, k).old) for b in (net.d1, net.d2, net.m1, net.m2, net.u2, net.u1) for k in ("c1", "c2")]; print(f"  LoRA taken out: everything as before, {look(sample(net, y, steps=20, guide=2.), y)['right']:.0%}")
    c = train(Control(copy.deepcopy(base)), X, Y, steps=1200, lr=1e-3, extra=outline(X), name="control"); T, U = data(128, 7); s = outline(T); a, b = sample(base, U, steps=20, guide=2.), sample(c, U, steps=20, guide=2., extra=s); far = lambda x: float((centre(x) - centre(T)).norm(dim=1).mean()); print(f"\nControlNet: sketch says where and how large\n  without sketch: right {look(a, U)['right']:.0%}, centre off by {far(a):.1f} pixels\n  with sketch:    right {look(b, U)['right']:.0%}, centre off by {far(b):.1f} pixels")
