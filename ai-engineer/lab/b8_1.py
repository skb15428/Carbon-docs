# Purpose: temperature, top-k and top-p written by hand, on the small GPT trained in B6: what each does to the chances of the next piece, and to 150 written pieces.
import math, numpy as np, torch
from b3_5 import Tokenizer
from b6_1 import DIR
from b6_2 import GPT, Config
END = 2047; tok = Tokenizer.load(DIR + "/tok.json")
def load(name="main_4000"): d = torch.load(f"{DIR}/{name}.pt"); m = GPT(Config(**d["c"])); m.load_state_dict(d["m"]); return m.eval()
@torch.no_grad()
def scores(m, ids): return m(torch.tensor([ids[-m.c.T:]]))[0, -1]          # scores for the next piece, one per piece in the vocabulary

def pick(z, temp=1., top_k=0, top_p=1., g=None):
    if temp == 0: return int(z.argmax())                                   # greedy
    z = z / temp                                                           # < 1 sharpens, > 1 flattens
    if top_k: z = z.masked_fill(z < z.topk(top_k).values[-1], -math.inf)   # keep the k best
    if top_p < 1:                                                          # keep the fewest best whose chances reach top_p
        s, i = z.sort(descending=True); p = s.softmax(-1); before = p.cumsum(-1) - p
        z = z.clone(); z[i[before >= top_p]] = -math.inf
    return int(torch.multinomial(z.softmax(-1), 1, generator=g))

@torch.no_grad()
def write(m, ids, n=150, seed=0, **k):
    g = torch.Generator().manual_seed(seed); out = list(ids)
    for _ in range(n): out.append(pick(scores(m, out), g=g, **k))
    return out[len(ids):]
@torch.no_grad()
def surprise(m, ids, new):                                                 # the model's own average loss on what was written
    t = torch.tensor([(ids + new)[-m.c.T - 1:]]); z = m(t[:, :-1])[0]; n = min(len(new), z.shape[0])
    return torch.nn.functional.cross_entropy(z[-n:], t[0, -n:]).item()
def repeats(a, n=4): g = [tuple(a[i:i + n]) for i in range(len(a) - n + 1)]; return 1 - len(set(g)) / len(g)
show = lambda ids: tok.decode(ids).replace("\n", " ⏎ ").replace("<|end|>", " ‖ ")          # ‖ = end of one description

if __name__ == "__main__":
    m = load()
    for text in ("Return the number of", "Parameters ⏎ ----------".replace(" ⏎ ", "\n")):
        p = scores(m, tok.encode(text)).softmax(-1); s, i = p.sort(descending=True)
        print(f"after “{text.replace(chr(10), ' ⏎ ')}”: best " + ", ".join(f"{tok.decode([int(j)])!r} {float(q):.0%}" for j, q in zip(i[:3], s[:3])))
        for t in (0.5, 1.0, 1.5):
            q = (scores(m, tok.encode(text)) / t).softmax(-1).sort(descending=True).values
            print(f"   temperature {t}: best piece {float(q[0]):4.0%}, pieces needed for 90% of the chance: {int((q.cumsum(0) < .9).sum()) + 1:4}")
        print(f"   top-k 50 keeps {float(s[:50].sum()):.0%} of the chance; top-p 0.9 keeps {int((s.cumsum(0) - s < .9).sum())} pieces")
    P = [tok.encode(t) for t in ("Return the number of", "If True, the", "Create a new", "This function", "The default")]
    print("\nsetting                 | repeated 4-piece runs | surprise of the model | one sample")
    for name, k in (("greedy", dict(temp=0)), ("temperature 0.7", dict(temp=.7)), ("temperature 1.0", dict(temp=1.)), ("temperature 1.5", dict(temp=1.5)),
                    ("1.0 + top-k 50", dict(temp=1., top_k=50)), ("1.0 + top-p 0.9", dict(temp=1., top_p=.9)), ("1.5 + top-p 0.9", dict(temp=1.5, top_p=.9))):
        outs = [write(m, p, seed=s, **k) for s, p in enumerate(P)]
        print(f"{name:23} | {np.mean([repeats(o) for o in outs]):19.0%}   | {np.mean([surprise(m, p, o) for p, o in zip(P, outs)]):13.2f}         | Return the number of{show(outs[0])[:60]}")
