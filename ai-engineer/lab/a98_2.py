# Purpose: CLIP in miniature: a picture encoder and a text encoder learn together, so that a picture and its caption end up close to each other. Then: choosing the right caption out of 16, recognising combinations never seen, and the famous blind spot (who is on the left?).
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from a98_1 import ViT
from pics import COLOURS, SHAPES, two, one, tensor
torch.manual_seed(0); torch.set_num_threads(2); WORDS = ["", "a", "left", "of", *COLOURS, *SHAPES]; ID = {w: i for i, w in enumerate(WORDS)}
def ids(texts, n=8): return torch.tensor([[ID[w] for w in t.split()][:n] + [0] * (n - len(t.split())) for t in texts])
class Text(nn.Module):
    def __init__(s, d=64, out=64): super().__init__(); s.e = nn.Embedding(len(WORDS), d); s.p = nn.Parameter(torch.randn(1, 8, d) * .02); s.body = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, 4, 2 * d, 0., batch_first=True, norm_first=True), 2, enable_nested_tensor=False); s.out = nn.Linear(d, out)
    def forward(s, t): return s.out(s.body(s.e(t) + s.p).mean(1))
class Clip(nn.Module):
    def __init__(s): super().__init__(); s.pic, s.text, s.warm = ViT(8, out=64), Text(), nn.Parameter(torch.tensor(2.6))
    def forward(s, x, t): a, b = F.normalize(s.pic(x), dim=1), F.normalize(s.text(t), dim=1); return a @ b.T * s.warm.exp()          # every picture against every caption
say1 = lambda c, s: f"a {c} {s}"; say2 = lambda a, b: f"a {a[0]} {a[1]} left of a {b[0]} {b[1]}"
SECRET = {("red", "triangle"), ("green", "cross"), ("blue", "circle")}          # these combinations are kept back from training
def pictures(n, seed, secret=False):
    r = np.random.default_rng(seed); X, T = [], []
    while len(X) < n:
        if len(X) % 2: i, s, c = one(r); ok = ((c, s) in SECRET) == secret; t = say1(c, s)
        else: i, a, b = two(r); ok = ((a in SECRET) or (b in SECRET)) == secret; t = say2(a, b)
        if ok: X.append(i); T.append(t)
    return tensor(X), T
def train(hard=False, steps=900, B=96):
    m = Clip(); X, T = pictures(8000, 0); t = ids(T); o = torch.optim.AdamW(m.parameters(), 1.5e-3); swap = ids([" ".join(w[5:8] + w[3:5] + w[:3]) if len(w := x.split()) == 8 else x for x in T]); pair = torch.tensor([len(x.split()) == 8 for x in T])
    for i in range(steps):
        j = torch.randint(0, len(X), (B,)); z = m(X[j], torch.cat([t[j], swap[j]]) if hard else t[j]); same = (t[j][:, None] == t[j][None]).all(-1); mask = same & ~torch.eye(B, dtype=torch.bool); z1 = z[:, :B].masked_fill(mask, -1e4)          # the same caption twice in the batch isn't a wrong one
        loss = F.cross_entropy(torch.cat([z1, z[:, B:].masked_fill(~pair[j][None], -1e4)], 1) if hard else z1, torch.arange(B)) + F.cross_entropy(z1.T, torch.arange(B)); loss.backward(); o.step(); o.zero_grad(); [g.__setitem__("lr", 1.5e-3 * (1 - i / steps)) for g in o.param_groups]
    return m.eval()
ALL = [say1(c, s) for c in COLOURS for s in SHAPES]
@torch.no_grad()
def caption(m, X, T): z = m(X, ids(ALL)); return np.mean([ALL[k] == t for k, t in zip(z.argmax(1).tolist(), T)])
@torch.no_grad()
def sides(m, seed=5, n=400): r = np.random.default_rng(seed); P = [two(r) for _ in range(n)]; X = tensor([p[0] for p in P]); z = [m(X, ids([f(a, b) for _, a, b in P])).diagonal() for f in (say2, lambda a, b: say2(b, a))]; return float((z[0] > z[1]).float().mean())
if __name__ == "__main__":
    m = train(); X, T = pictures(1200, 1); k = [i for i, t in enumerate(T) if len(t.split()) == 3]; Xs, Ts = pictures(1200, 2, True); ks = [i for i, t in enumerate(Ts) if len(t.split()) == 3]
    print(f"16 captions, which one fits the picture? {caption(m, X[k], [T[i] for i in k]):.0%} right (chance 6%)\nthe three combinations it has never seen:   {caption(m, Xs[ks], [Ts[i] for i in ks]):.0%} right")
    print(f"“a red circle left of a blue square” or the other way round? {sides(m):.0%} right (chance 50%)"); h = train(hard=True); print(f"trained with the swapped caption as a wrong one:            {sides(h):.0%}")
    with torch.no_grad(): r = np.random.default_rng(9); P = [one(r) for _ in range(600)]; V = F.normalize(m.pic(tensor([p[0] for p in P])), dim=1); q = F.normalize(m.text(ids(["a yellow cross"])), dim=1); top = (V @ q.T)[:, 0].topk(10).indices.tolist(); print(f"\nsearching 600 pictures for “a yellow cross”: {sum(P[i][1:] == ('cross', 'yellow') for i in top)} of the first 10 are one")
