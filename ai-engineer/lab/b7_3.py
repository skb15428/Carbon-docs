# Purpose: how to hunt calmly: six checks that take a minute together and need no idea where the mistake is. First on the script with all five mistakes, then removing one mistake at a time until everything's green.
import math, torch
from torch.nn import functional as F
from b6_1 import Batches
from b7_1 import BUGS, make
def checkup(bugs):
    ok = {}; m = make(bugs); b = Batches("train", 64, 16, 5); x, y = b(); V = m.c.V
    m.train(); L0 = m.loss(x, y).item(); ok["step 0 = ln V"] = abs(L0 - math.log(V)) < .3
    m.eval(); z = m(x); w = x.clone(); w[:, 40:] = torch.randint(0, V, (16, 24)); ok["no look ahead"] = torch.allclose(m(w)[:, :40], z[:, :40], atol=1e-4)
    m.train("mode" in bugs); ok["same twice"] = torch.equal(m(x[:1]), m(x[:1]))
    m.train(); m.loss(x, y).backward(); ok["every weight gets a gradient"] = all(p.grad is not None and p.grad.abs().sum() > 0 for p in m.parameters())
    m = make(bugs, drop=0.); o = torch.optim.AdamW(m.parameters(), 3e-3)
    for _ in range(150): L = m.loss(x, y); o.zero_grad(); L.backward(); o.step()
    ok["learns one batch by heart"] = L.item() < .5
    m = make(bugs, drop=0.); o = torch.optim.AdamW(m.parameters(), 3e-3); g = torch.Generator().manual_seed(0)
    for _ in range(150): r = torch.randint(0, V, (16, 65), generator=g); L = m.loss(r[:, :-1], r[:, 1:]); o.zero_grad(); L.backward(); o.step()
    ok["chance stays at ln V"] = L.item() > math.log(V) - .5; return ok
if __name__ == "__main__":
    left = list(BUGS); names = None
    while True:
        r = checkup(tuple(left)); names = names or list(r); print(f"{'still in: ' + ', '.join(left) if left else 'nothing left':48}" + " ".join("■" if v else "✗" for v in r.values()))
        if not left: break
        left.pop(0)
    print("\ncolumns:", " | ".join(f"{i + 1} {n}" for i, n in enumerate(names)))
