# Purpose: repetition penalties by hand: greedy writing falls into loops; a penalty on pieces already used breaks them, and also breaks text that should repeat (a list of parameters).
import numpy as np, torch
from b8_1 import load, tok, END, show, repeats, surprise, scores

def penalise(z, seen, ctrl=1., freq=0., pres=0.):
    z = z.clone(); ids = torch.tensor(sorted(set(seen))); counts = torch.bincount(torch.tensor(seen), minlength=z.shape[0]).float()
    if ctrl != 1: s = z[ids]; z[ids] = torch.where(s > 0, s / ctrl, s * ctrl)          # CTRL style: every piece already seen becomes less likely
    return z - freq * counts - pres * (counts > 0).float()                           # OpenAI style: per use, and once for being used at all
@torch.no_grad()
def greedy(m, ids, n=150, **k):
    out = list(ids)
    for _ in range(n): out.append(int(penalise(scores(m, out), out, **k).argmax()))
    return out[len(ids):]
def longest_loop(a):                                                                 # the longest stretch that is one short pattern again and again
    best = 0
    for p in range(1, 9):
        run = 0
        for i in range(p, len(a)): run = run + 1 if a[i] == a[i - p] else 0; best = max(best, run + p if run >= p else 0)
    return best

if __name__ == "__main__":
    m = load(); P = [tok.encode(t) for t in ("Return the number of", "If True, the", "Create a new", "This function", "The default")]
    form = tok.encode("Parameters\n----------\nx : int\n    The first value.\ny : int\n    The second"); v = tok.encode(" value")[0]   # here “ value” should come again
    print("greedy with          | repeated 4-piece runs | longest loop | surprise | chance of “ value” | “The second” goes on with")
    for name, k in (("no penalty", {}), ("CTRL 1.2", dict(ctrl=1.2)), ("CTRL 1.5", dict(ctrl=1.5)), ("CTRL 2.0", dict(ctrl=2.)), ("frequency 0.5", dict(freq=.5)), ("presence 1.0", dict(pres=1.))):
        outs = [greedy(m, p, **k) for p in P]; z = greedy(m, form, 3, **k); pv = float(penalise(scores(m, form), form, **k).softmax(-1)[v])
        print(f"{name:21} | {np.mean([repeats(o) for o in outs]):19.0%}   | {np.mean([longest_loop(o) for o in outs]):8.0f}     | {np.mean([surprise(m, p, o) for p, o in zip(P, outs)]):6.2f}   | {pv:12.0%}       | {show(z)!r}")
    print("\nno penalty: Return the number of" + show(greedy(m, P[0], 60)))
    print("CTRL 1.5:   Return the number of" + show(greedy(m, P[0], 60, ctrl=1.5)))
