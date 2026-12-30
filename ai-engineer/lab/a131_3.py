# Purpose: reading the curves. Four runs that look different, what the loss on training and on new examples shows in each, and a small function that names the problem.
import json, os
from lab import DIR
from tune import Net, fit, loss, make
RUNS = {"healthy": dict(n=1600, lr=1e-2), "learning rate too small": dict(n=1600, lr=3e-4), "learning rate too large": dict(n=1600, lr=.3), "too few examples": dict(n=60, lr=1e-2)}
def curve(name, steps=500):
    p = f"{DIR}/cache/curve-{name.replace(' ', '-')}.json"
    if not os.path.exists(p):
        kw = RUNS[name]; T, V, m, C = make(kw["n"], 1), make(64, 994), Net(), []; import torch
        def look(i, l):
            if i % 50 == 0 or i == steps - 1:
                with torch.no_grad(): C.append((i, float(loss(m, T[:32])), float(loss(m, V))))
        fit(m, T, steps, kw["lr"], how="lora", rank=8, watch=look); json.dump(C, open(p, "w"))
    return json.load(open(p))
def diagnose(C):
    tr, va = [c[1] for c in C], [c[2] for c in C]; best = min(range(len(C)), key=lambda i: va[i])
    if not all(x == x for x in tr): return "explodes (nan): learning rate ÷ 10"
    if max(tr[2:]) > 1.5 * tr[0] or tr[-1] > .5 * tr[0]: return "falls apart: learning rate ÷ 10"
    if va[-1] > 1.3 * va[best] and va[-1] > 3 * tr[-1]: return f"learns by heart from step {C[best][0]}: stop there, more examples"
    if va[-1] < .1: return "both fall side by side: healthy, a bit longer still brings something"
    return "falls much too slowly: larger learning rate"
if __name__ == "__main__":
    for n in RUNS: C = curve(n); print(f"{n:24} → {diagnose(C)}\n   step     " + " ".join(f"{c[0]:6}" for c in C[::2]) + "\n   training " + " ".join(f"{c[1]:6.3f}" for c in C[::2]) + "\n   new ones " + " ".join(f"{c[2]:6.3f}" for c in C[::2]), flush=True)
