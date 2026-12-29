# nf4.py: rounding numbers to 4 bits the way QLoRA does: 16 steps that lie closer together where most weights are (NF4), one scale per 64 numbers, and the scales themselves rounded to 8 bits (double quantization). Used by page 130.
import torch
NF4 = torch.tensor([-1., -.6961928, -.5250731, -.3949175, -.2844414, -.1847734, -.0910500, 0., .0795803, .1609302, .2461123, .3379152, .4407098, .5626170, .7229568, 1.])          # 16 steps taken from the bell curve
EVEN = torch.linspace(-7, 7, 15) / 7          # the ordinary 4-bit steps
def nearest(x, steps): return steps[torch.bucketize(x, (steps[1:] + steps[:-1]) / 2)]
def squeeze(w, steps=NF4, group=64, double=False):          # what the numbers look like after rounding
    v = w.reshape(-1); n = -len(v) % group; v = torch.cat([v, v.new_zeros(n)]).view(-1, group); s = v.abs().amax(1, keepdim=True).clamp(min=1e-9)
    if double: q = torch.cat([s[:, 0], s.new_zeros(-len(s) % 256)]).view(-1, 256); lo = q.amin(1, keepdim=True); st = (q.amax(1, keepdim=True) - lo).clamp(min=1e-9) / 255; s = (((q - lo) / st).round() * st + lo).view(-1)[:len(s), None].clamp(min=1e-9)
    return (nearest(v / s, steps) * s).view(-1)[:w.numel()].view(w.shape)
def bits(group=64, double=False): return 4 + (8 / group + 64 / (group * 256) if double else 32 / group)          # bits per weight, scales included
def freeze4(m, **kw):          # round all the tables of our small model; they stay fixed afterwards
    with torch.no_grad(): [t.w.copy_(squeeze(t.w, **kw)) for t in m.tables()]
    return m
