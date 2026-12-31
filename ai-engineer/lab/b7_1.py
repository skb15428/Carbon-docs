# Purpose: the script you're given: the small GPT from B6 with five switches, one per planted mistake. Each mistake runs without an error message. Here: what each one does, alone, in 300 steps.
import math, torch
from torch import nn; from torch.nn import functional as F
from b6_1 import Batches
from b6_2 import GPT, Config, turn
BUGS = ("mask", "axis", "scale", "labels", "mode")
class Broken(GPT):
    def __init__(s, c, bugs=()):
        super().__init__(c); s.bugs = set(bugs)
        for b in s.blocks: b.att.forward = (lambda a: lambda x, cs, cache=None: s.attend(a, x, cs))(b.att)
    def attend(s, a, x, cs):
        B, T, D = x.shape; c = s.c; q = a.q(x).view(B, T, c.H, a.d).transpose(1, 2); k, v = (t.view(B, T, c.G, a.d).transpose(1, 2).repeat_interleave(c.H // c.G, 1) for t in a.kv(x).chunk(2, -1)); q, k = turn(q, cs), turn(k, cs)
        y = F.scaled_dot_product_attention(q, k, v, is_causal="mask" not in s.bugs, scale=1. if "scale" in s.bugs else None, dropout_p=c.drop if a.training else 0.); return a.o(y.transpose(1, 2).reshape(B, T, D))
    def loss(s, x, y):
        if "labels" in s.bugs: y = x          # the answer isn't moved on by one
        z = s(x); return -F.log_softmax(z, 1).gather(2, y[..., None]).mean() if "axis" in s.bugs else F.cross_entropy(z.flatten(0, 1), y.flatten())          # dim 1 is time, not the vocabulary
def make(bugs=(), seed=0, D=128, H=2, L=2, T=64, drop=.1): torch.manual_seed(seed); return Broken(Config(D=D, H=H, G=1, L=L, T=T, drop=drop), bugs)
def train(m, steps=300, chance=False, B=32, lr=3e-3, seed=0):
    b = Batches("train", m.c.T, B, seed); o = torch.optim.AdamW(m.parameters(), lr); g = torch.Generator().manual_seed(seed); m.train(); first = None
    for k in range(steps):
        x, y = b()
        if chance: x = torch.randint(0, m.c.V, x.shape, generator=g); y = torch.roll(x, -1, 1)          # pure chance: nobody can know the next one
        L = m.loss(x, y); first = first if first is not None else L.item(); o.zero_grad(); L.backward(); o.step()
    return first, L.item()
@torch.no_grad()
def exam(m, train_mode=False): m.train(train_mode); b = Batches("val", m.c.T, 32, 1); r = sum(F.cross_entropy(m(x).flatten(0, 1), y.flatten()).item() for x, y in (b() for _ in range(10))) / 10; m.eval(); return r
@torch.no_grad()
def write(m, t, n=30):
    for _ in range(n): t = torch.cat([t, m(t[:, -m.c.T:])[:, -1:].argmax(-1)], 1)
    return t
def table(rows):
    print(f"{'':10}{'step 0':>8}{'step 300':>10}{'exam':>7}{'chance':>8}{'  greedy twice the same?':>26}")
    for bugs in rows:
        m = make(bugs); a, b = train(m); e = exam(m, "mode" in bugs); m.train("mode" in bugs); p = torch.tensor([[17, 52, 99, 7]]); w1, w2 = write(m, p), write(m, p); _, c = train(make(bugs), chance=True); print(f"{'+'.join(bugs) or '(right)':10}{a:8.2f}{b:10.2f}{e:7.2f}{c:8.2f}{'yes' if torch.equal(w1, w2) else 'NO':>26}")
if __name__ == "__main__":
    print(f"ln of the vocabulary = {math.log(2048):.2f}: that's where step 0 and pure chance should be\n"); table([()] + [(b,) for b in BUGS])
