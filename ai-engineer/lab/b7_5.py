# Purpose: solution to the exercise: a training script with three hidden mistakes that the five above don't cover. Each is found by one look at a number, and fixed in one line.
import math, torch
from torch.nn import functional as F
from b6_1 import Batches
from b7_1 import make
def script(fixed=False, steps=300):
    torch.manual_seed(0); m = make(drop=0.); o = torch.optim.AdamW(m.parameters(), 3e-3); tr = Batches("train", 64, 32, 0); ex = Batches("val" if fixed else "train", 64, 32, 1); norms, log = [], []          # mistake 1: the "exam" comes from the training text
    for k in range(steps):
        x, y = tr(); L = m.loss(x, y)
        if fixed: o.zero_grad()          # mistake 2: without it every gradient is added to all the ones before
        if not fixed: n = torch.nn.utils.clip_grad_norm_(m.parameters(), 1.)          # mistake 3: clipped BEFORE backward: there's nothing there yet, or only the old ones
        L.backward()
        if fixed: n = torch.nn.utils.clip_grad_norm_(m.parameters(), 1.)
        o.step(); norms.append(float(n)); log.append(L.item())
    with torch.no_grad(): m.eval(); e = sum(F.cross_entropy(m(x).flatten(0, 1), y.flatten()).item() for x, y in (ex() for _ in range(10))) / 10; m.eval(); fresh = Batches("val", 64, 32, 7); f = sum(F.cross_entropy(m(x).flatten(0, 1), y.flatten()).item() for x, y in (fresh() for _ in range(10))) / 10
    return log, norms, e, f
if __name__ == "__main__":
    for fixed in (False, True): log, n, e, f = script(fixed); print(f"{'fixed ' if fixed else 'as given'}: loss 0 / 100 / 300: {log[0]:.2f} {log[99]:.2f} {log[-1]:.2f} | gradient size at step 1 / 50 / 300: {n[1]:.1f} {n[49]:.1f} {n[-1]:.1f} | “exam” {e:.2f}, really new text {f:.2f}")
    assert n[1] < 5; print("everything right")
