# Purpose: flow matching: instead of winding paths from noise to picture, straight ones. The network learns the direction of travel. With straight paths you can take bigger steps: how good are both ways with 1, 2, 4, 8 and 20 steps? And how straight are the paths really?
import torch
from paint import NONE, UNet, data, look, sample, train
@torch.no_grad()
def bend(net, y, kind, steps=50):          # how much longer is the path than the straight line from start to finish?
    g = torch.Generator().manual_seed(3); x = torch.randn(len(y), 3, 16, 16, generator=g); a, way = x.clone(), 0.; from paint import sig
    T = torch.linspace(.995, 0., steps + 1)
    for s, t in zip(T, T[1:]):
        v = net(x, s.repeat(len(y)), y)
        if kind == "flow": n = x + (t - s) * v
        else: x0 = ((x - (1 - sig(s)).sqrt() * v) / sig(s).sqrt()).clamp(-1.1, 1.1); e = (x - sig(s).sqrt() * x0) / (1 - sig(s)).sqrt(); n = sig(t).sqrt() * x0 + (1 - sig(t)).sqrt() * e
        way = way + (n - x).flatten(1).norm(dim=1); x = n
    return float((way / (x - a).flatten(1).norm(dim=1)).mean())
if __name__ == "__main__":
    X, Y = data(8000, 0); D, S = train(UNet(), X, Y, name="unet"), train(UNet(), X, Y, "flow", name="flow"); y = torch.arange(16).repeat(16); print("steps | diffusion: ordered, clean | flow matching: ordered, clean")
    for n in (1, 2, 4, 8, 20, 50): a, b = look(sample(D, y, steps=n, guide=2.), y), look(sample(S, y, "flow", steps=n, guide=2.), y); print(f"{n:5} | {a['right']:17.0%}, {a['clean']:4.0%}   | {b['right']:21.0%}, {b['clean']:4.0%}")
    print(f"\nlength of the path ÷ straight line: diffusion {bend(D, y, 'diffusion'):.2f}, flow matching {bend(S, y, 'flow'):.2f} (1.00 = dead straight)\n\nthe exercise for the network, one number: picture 0.8, noise −0.4, time 0.25 → mixture 0.75 × 0.8 + 0.25 × (−0.4) = {.75 * .8 - .1:.2f}, direction to learn: noise − picture = {-.4 - .8:.1f}")
