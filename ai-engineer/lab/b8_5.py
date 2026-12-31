# Purpose: exercise solution: add min-p sampling (keep every piece at least min_p times as likely as the best one) and compare it with top-p, at a normal and a high temperature.
import math, numpy as np, torch
from b8_1 import load, tok, scores, surprise, repeats, pick

def pick_min_p(z, temp=1., min_p=.1, g=None):
    p = (z / temp).softmax(-1); keep = p >= min_p * p.max()          # the bar moves with how sure the model is
    return int(torch.multinomial(torch.where(keep, p, 0.), 1, generator=g)), int(keep.sum())
@torch.no_grad()
def write(m, ids, how, n=150, seed=0):
    g = torch.Generator().manual_seed(seed); out = list(ids)
    for _ in range(n): z = scores(m, out); out.append(how(z, g))
    return out[len(ids):]

if __name__ == "__main__":
    m = load()
    for text in ("Return the number of", "Parameters\n----------"):
        z = scores(m, tok.encode(text)); p = z.softmax(-1); s = p.sort(descending=True).values
        print(f"after “{text.replace(chr(10), ' ⏎ ')}”: top-p 0.9 keeps {int((s.cumsum(0) - s < .9).sum()):3} pieces, min-p 0.1 keeps {pick_min_p(z)[1]:3}")
    P = [tok.encode(t) for t in ("Return the number of", "If True, the", "Create a new", "This function", "The default")]
    print("\nsetting                   | surprise | repeated 4-piece runs")
    res = {}
    for name, how in (("top-p 0.9, temperature 1.0", lambda z, g: pick(z, 1., top_p=.9, g=g)), ("min-p 0.1, temperature 1.0", lambda z, g: pick_min_p(z, 1., .1, g)[0]),
                      ("top-p 0.9, temperature 1.5", lambda z, g: pick(z, 1.5, top_p=.9, g=g)), ("min-p 0.1, temperature 1.5", lambda z, g: pick_min_p(z, 1.5, .1, g)[0])):
        outs = [write(m, p, how, seed=s) for s, p in enumerate(P)]; res[name] = np.mean([surprise(m, p, o) for p, o in zip(P, outs)])
        print(f"{name:25} | {res[name]:6.2f}   | {np.mean([repeats(o) for o in outs]):10.0%}")
    z = torch.randn(2048) * 3; p = z.softmax(-1); _, n = pick_min_p(z, 1., .1)
    assert n == int((p >= .1 * p.max()).sum()) and n >= 1                          # it keeps exactly the pieces above the bar, and always the best one
    assert res["min-p 0.1, temperature 1.5"] < res["top-p 0.9, temperature 1.5"]   # at a high temperature min-p lets in less rubbish
    print("everything right")
