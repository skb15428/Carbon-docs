# Purpose: 5,000 styles, one painter: “like my grandma’s embroidery”. A style is a small addition (LoRA), learnt from a few pictures. Really trained here: three styles, then three people with three styles in the same round. And: which card should an order go to?
import os, random, time, torch, torch.nn as nn, torch.nn.functional as F
from collections import OrderedDict
from lab import DIR
from paint import NONE, UNet, data, look, mix, sample, size, train
class Styled(nn.Module):          # a layer of the painter + the additions; who gets which is written in `who`
    def __init__(s, c, r=4): super().__init__(); s.c = c; s.r = r; s.A, s.B, s.who = nn.ModuleDict(), nn.ModuleDict(), None
    def add(s, name): s.A[name] = nn.Conv2d(s.c.in_channels, s.r, s.c.kernel_size, padding=s.c.padding, bias=False); s.B[name] = nn.Conv2d(s.r, s.c.out_channels, 1, bias=False); nn.init.zeros_(s.B[name].weight)
    def forward(s, x):
        y = s.c(x)
        if s.who and len(set(s.who)) == 1: return y if s.who[0] is None else y + s.B[s.who[0]](s.A[s.who[0]](x))
        for n in set(s.who or []) - {None}: i = torch.tensor([k for k, w in enumerate(s.who * (len(x) // len(s.who))) if w == n]); y = y.index_add(0, i, s.B[n](s.A[n](x[i])))
        return y
def styled(net):
    for m in list(net.modules()):
        for k, c in list(m.named_children()):
            if isinstance(c, nn.Conv2d): setattr(m, k, Styled(c))
    return net
layers = lambda net: [m for m in net.modules() if isinstance(m, Styled)]
def wear(net, who): [setattr(m, "who", who) for m in layers(net)]
STYLES = {"night": lambda x: torch.where((x > .8).all(1, keepdim=True), torch.full_like(x, -.8), x), "striped": lambda x: torch.where((torch.arange(16) % 4 < 2)[None, None, :, None] & ~(x > .8).all(1, keepdim=True), torch.full_like(x, .92), x), "sepia": lambda x: x.mean(1, keepdim=True) * .6 + torch.tensor([.35, .1, -.25])[None, :, None, None]}
def learn(net, name, n=24, steps=300):
    [m.add(name) for m in layers(net)]; P = [p for m in layers(net) for p in [m.A[name].weight, m.B[name].weight]]; f = f"{DIR}/cache/paint-lora-{name}.pt"
    if os.path.exists(f): [p.data.copy_(q) for p, q in zip(P, torch.load(f))]; return sum(p.numel() for p in P)
    X, Y = data(n, 500); X = STYLES[name](X); wear(net, [name]); o = torch.optim.AdamW(P, 4e-3); torch.manual_seed(1)
    for i in range(steps): j = torch.randint(0, n, (24,)); e = torch.randn_like(X[j]); t = torch.rand(24) * .98 + .01; z, goal = mix(X[j], e, t, "diffusion"); F.mse_loss(net(z, t, Y[j]), goal).backward(); o.step(); o.zero_grad(); [g.__setitem__("lr", 4e-3 * (1 - i / steps)) for g in o.param_groups]
    torch.save([p.data for p in P], f); return sum(p.numel() for p in P)
def near(x, y): X = data(400, 77); return {s: float(torch.stack([(f(X[0]).flatten(1) - a.flatten()).pow(2).mean(1).min() for a in x]).mean()) for s, f in {"plain": lambda v: v, **STYLES}.items()}          # which style's real pictures is it closest to?
def send(rule, cards=16, slots=12, styles=5000, n=60_000, load=3., paint=5., rate=2.1, seed=0):          # every card holds 12 styles; fetching one costs 3 s
    r = random.Random(seed); w = [1 / (i + 1) ** 1.05 for i in range(styles)]; L = [OrderedDict() for _ in range(cards)]; free = [0.] * cards; t = hit = wait = busy = 0.
    for s in r.choices(range(styles), w, k=n):
        t += r.expovariate(rate); order = sorted(range(cards), key=lambda c: free[c]); c = order[0]
        if rule == "knows it":
            have = [c for c in order if s in L[c]]; c = have[0] if have and max(free[have[0]] - t, 0) <= max(free[order[0]] - t, 0) + load else order[0]
        h = s in L[c]; hit += h; L[c].pop(s, None); L[c][s] = 1; d = paint + (0 if h else load); free[c] = max(free[c], t) + d; wait += free[c] - t; busy += d
        if len(L[c]) > slots: L[c].popitem(last=False)
    return hit / n, wait / n, busy / (t * cards)
if __name__ == "__main__":
    X, Y = data(8000, 0); net = styled(train(UNet(), X, Y, name="unet")).eval(); [p.requires_grad_(False) for p in net.parameters()]; big = size(net); torch.set_grad_enabled(True); N = {s: learn(net, s) for s in STYLES}; torch.set_grad_enabled(False)
    print(f"painter: {big:,} numbers; one style: {N['night']:,} ({N['night'] / big:.0%}), learnt from 24 pictures"); y = torch.arange(16); print("\nordered   | distance to real pictures of the style:  plain | night | striped | sepia"); 
    for s in [None, *STYLES]: wear(net, [s]); x = sample(net, y, guide=2., seed=3); d = near(x, y); print(f"{s or 'plain':9} | {'':39} {d['plain']:5.3f} | {d['night']:5.3f} | {d['striped']:7.3f} | {d['sepia']:.3f}")
    who = ["night", "striped", "sepia", None]; y4 = torch.tensor([1, 6, 11, 12]); wear(net, who); torch.manual_seed(0); z = torch.randn(4, 3, 16, 16); t = torch.full((4,), .4); M = net(z, t, y4); A = []
    for i, w in enumerate(who): wear(net, [w]); A.append(net(z[i:i + 1], t[:1], y4[i:i + 1]))
    print(f"\nfour people, four styles, one round: largest difference from one by one {float((M - torch.cat(A)).abs().max()):.6f}")
    wear(net, [None]); reps = lambda f: min((lambda a: (f(), time.perf_counter() - a)[1])(time.perf_counter()) for _ in range(15)) * 1000; z, t, y = torch.randn(8, 3, 16, 16), torch.full((8,), .4), torch.arange(8); a = reps(lambda: net(z, t, y)); wear(net, ["night"]); b = reps(lambda: net(z, t, y)); wear(net, ["night", "striped", "sepia", "night"]); c = reps(lambda: net(z, t, y)); print(f"a round of 8: without a style {a:.1f} ms, all the same style {b:.1f} ms, three styles mixed {c:.1f} ms")
    print("\n5,000 styles, 16 cards with room for 12 each (calculated)\nway                              | style already there | mean wait | cards busy"); [print(f"{n:33}| {h:19.0%} | {w:7.1f} s | {b:9.0%}") for n, k in (("to whichever card is free first", {"rule": "free"}), ("to one that already has the style", {"rule": "knows it"}), ("+ kept in the machine's memory", {"rule": "knows it", "load": .3})) for h, w, b in [send(**k)]]
