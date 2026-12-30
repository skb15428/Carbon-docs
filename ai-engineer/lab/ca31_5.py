# Purpose: “like this, but in blue”. A picture says a thousand words, only not that one. Five ways of putting picture and word together; the catalogue has each lamp in eight colours.
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from looks import *
C = list(HUE)
class Mix(nn.Module):          # picture vector + word → vector of the wished-for product
    def __init__(s, d=64): super().__init__(); s.w = nn.Embedding(8, d); s.n = nn.Sequential(nn.Linear(2 * d, 256), nn.ReLU(), nn.Linear(256, d)); s.g = nn.Sequential(nn.Linear(2 * d, 256), nn.ReLU(), nn.Linear(256, d), nn.Sigmoid())
    def forward(s, v, c): x = torch.cat([v, s.w(c)], 1); return F.normalize(s.g(x) * v + s.n(x), dim=1)          # how much of the picture stays, and what's added
class Hue(nn.Module):          # reads the main colour off a vector
    def __init__(s): super().__init__(); s.n = nn.Sequential(nn.Linear(64, 128), nn.ReLU(), nn.Linear(128, 8))
    def forward(s, v): return s.n(v)
if __name__ == "__main__":
    e = eye(); r = np.random.default_rng(6); n = 6000; I = r.choice(20_000, n, replace=False); hu = r.integers(8, size=n); A, B = e.look([shot(Product(int(i)), r) for i in I]), e.look([clean(Product(int(i), C[h])) for i, h in zip(I, hu)]); A, B, Y = torch.tensor(A), torch.tensor(B), torch.tensor(hu)
    def fit(m, lr=2e-3): o = torch.optim.Adam(m.parameters(), lr); torch.manual_seed(0); return m, o
    m, o = fit(Mix())
    for _ in range(1200): j = torch.randint(n, (256,)); L = m(A[j], Y[j]) @ B[j].T / .07; o.zero_grad(); F.cross_entropy(L, torch.arange(256)).backward(); o.step()
    h, o = fit(Hue())
    for _ in range(600): j = torch.randint(n, (256,)); o.zero_grad(); F.cross_entropy(h(B[j]), Y[j]).backward(); o.step()
    P = [Product(NEW + i) for i in range(700)]; cat = [(i, c) for i in range(700) for c in range(8)]; V = e.look([clean(Product(NEW + i, C[c])) for i, c in cat]); T = [(i, int(r.choice([c for c in range(8) if C[c] != P[i].name]))) for i in range(500)]; X = e.look([shot(P[i], r) for i, _ in T]); wc = torch.tensor([c for _, c in T])
    with torch.no_grad(): M = m(torch.tensor(X), wc).numpy(); hv = torch.softmax(h(torch.tensor(V)), 1).numpy()
    mean = np.stack([B[Y == c].mean(0).numpy() for c in range(8)]) - B.numpy().mean(0); col = np.array([c for _, c in cat]); idx = {x: k for k, x in enumerate(cat)}; want = [idx[t] for t in T]; ways = {"only the picture": X @ V.T, "only the word “blue”": mean[wc] @ V.T, "picture + word, simply added": (X + mean[wc]) @ V.T, "first filter by colour, then the picture": np.where(hv[:, wc].T > .5, X @ V.T, -9), "learned to put them together": M @ V.T, "learned, and the filter on top": np.where(hv[:, wc].T > .2, M @ V.T, -9)}
    print(f"“like this, but in …”: 5,600 products (700 shapes in 8 colours), 500 wishes; the colour's read off the picture and right in {np.mean(hv.argmax(1) == col):.0%}\n\nway                                      | exactly the one on 1st place | among ten | colour right | shape right (of ten)")
    for k, s in ways.items(): R = np.argsort(-s, 1)[:, :10]; print(f"{k:41}| {np.mean([w == x[0] for w, x in zip(want, R)]):27.0%} | {np.mean([w in x for w, x in zip(want, R)]):9.0%} | {np.mean([col[x] == t[1] for x, t in zip(R, T)]):12.0%} | {np.mean([np.array([cat[j][0] for j in x]) == t[0] for x, t in zip(R, T)]):.0%}")
