# Purpose: two customers want more than there is. Who gets how much? Fair by number of requests or by tokens, with different plans, and what happens to the share of somebody who's asleep.
import numpy as np
def share(want, weight, cap):          # max-min fair with weights: whoever needs less than his share gets everything, the rest is divided among the others
    got, open_, left = {k: 0. for k in want}, set(want), float(cap)
    while open_ and left > 1e-9:
        w = sum(weight[k] for k in open_); full = [k for k in open_ if want[k] - got[k] <= left * weight[k] / w + 1e-9]
        if not full: [got.__setitem__(k, got[k] + left * weight[k] / w) for k in open_]; break
        for k in full: left -= want[k] - got[k]; got[k] = want[k]; open_.discard(k)
    return got
def turns(size, by, cap=1_000_000):          # who's next? By number of requests so far or by tokens so far, divided by the weight
    used = {k: 0. for k in size}; tok = dict(used)
    while sum(tok.values()) < cap: k = min(used, key=used.get); used[k] += 1 if by == "requests" else size[k]; tok[k] += size[k]
    s = sum(tok.values()); return {k: tok[k] / s for k in tok}
if __name__ == "__main__":
    size = dict(Asha=500, Ravi=15000); print("both always want more. Asha asks short questions (500 tokens), Ravi sends contracts (15,000)"); [print(f"  fair by {b:9} → " + ", ".join(f"{k} {v:.0%} of the capacity" for k, v in turns(size, b).items())) for b in ("requests", "tokens")]
    W = dict(gold=6, silver=3, free=1); print("\ncapacity 100, weights 6 : 3 : 1\nwants (gold, silver, free) | fixed shares → used   | share out what's left → used")
    for want in (dict(gold=100, silver=100, free=100), dict(gold=10, silver=100, free=100), dict(gold=0, silver=0, free=80), dict(gold=20, silver=20, free=20)): f = {k: min(want[k], 10. * W[k]) for k in W}; s = share(want, W, 100); fmt = lambda d: " / ".join(f"{d[k]:.0f}" for k in W); print(f"{fmt(want):26} | {fmt(f):13} → {sum(f.values()):4.0f} | {fmt(s):13} → {sum(s.values()):.0f}")
