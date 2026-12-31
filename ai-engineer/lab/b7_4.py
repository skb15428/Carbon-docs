# Purpose: the loss at step 0, before any learning, says a lot. Six scripts, the number each one shows, and what it means. One of them looks perfect and is broken.
import math, torch
from torch.nn import functional as F
from b6_1 import Batches
from b7_1 import make
V = 2048
def run(kind, steps=200):
    m = make((("axis",) if kind == "softmax along time" else ()), drop=0.)
    if kind == "embedding ~ N(0, 1)": torch.nn.init.normal_(m.e.weight, 0, 1.)
    if kind == "a large first step": pass
    def loss(x, y):
        z = m(x)
        if kind == "softmax put in front": z = z.softmax(-1)          # cross_entropy does its own softmax: this one's too many
        if kind == "too sure (×100)": z = z * 100
        if kind == "embedding ~ N(0, 1)" or kind == "right" or kind == "softmax put in front" or kind == "too sure (×100)": return F.cross_entropy(z.flatten(0, 1), y.flatten())
        return m.loss(x, y)
    b = Batches("train", 64, 32, 0); o = torch.optim.AdamW(m.parameters(), 3e-3); log = []
    for k in range(steps): x, y = b(); L = loss(x, y); log.append(L.item()); o.zero_grad(); L.backward(); o.step()
    return log[0], log[-1]
if __name__ == "__main__":
    print(f"expected at step 0: ln {V} = {math.log(V):.2f}. Softmax along the time axis would give ln 64 = {math.log(64):.2f}\n\n{'':24}{'step 0':>8}{'step 200':>10}")
    for k in ("right", "embedding ~ N(0, 1)", "too sure (×100)", "softmax along time", "softmax put in front"): a, b = run(k); print(f"{k:24}{a:8.2f}{b:10.2f}")
