# Purpose: the photo shows a café with a lamp, a vase, a chair and a wall. Searching with the whole picture finds other cafés. A small detector says where something is and what it is; then each object's searched for by itself.
import numpy as np, cv2, torch, torch.nn as nn, torch.nn.functional as F
from looks import *
W = 128; G = 16          # the picture and the grid of the detector (one cell = 8 pixels)
def scene(r, base=0, n=None, span=20_000):
    x = wall(W, W, r); B, P = [], []
    for _ in range(n or int(r.integers(2, 6))):
        for _ in range(20):
            u = r.uniform(11, 23); cx, cy = r.uniform(u, W - u), r.uniform(u, W - u)
            if all(abs(cx - a) > (u + c) * .85 or abs(cy - b) > (u + c) * .85 for a, b, c in B): p = Product(base + int(r.integers(span))); p.paint(x, cx, cy, u); B.append((cx, cy, u)); P.append(p); break
    x = x.astype(np.float32) * r.uniform(.6, 1.15) * (1 + r.normal(0, .06, 3)) + r.normal(0, 6, x.shape); return cv2.GaussianBlur(np.clip(x, 0, 255).astype(np.uint8), (0, 0), r.uniform(.3, .8)), B, P
class Finder(nn.Module):          # for every cell: is there the middle of something? how large? where exactly? what kind?
    def __init__(s, w=24): super().__init__(); c = lambda a, b, k=2: nn.Sequential(nn.Conv2d(a, b, 3, k, 1), nn.BatchNorm2d(b), nn.ReLU()); s.n = nn.Sequential(c(3, w), c(w, 2 * w), c(2 * w, 3 * w), c(3 * w, 3 * w, 1), nn.Conv2d(3 * w, 3 * w, 3, padding=2, dilation=2), nn.ReLU(), c(3 * w, 3 * w, 1), nn.Conv2d(3 * w, 10, 1))
    def forward(s, x): return s.n(x)
def step(m, r, i, B=24):
    D = [scene(r) for _ in range(B)]; o = m(tens([d[0] for d in D])); hm = torch.zeros(B, G, G); L = 0; J = []
    for b, (_, bx, ps) in enumerate(D):
        for (cx, cy, u), p in zip(bx, ps): gx, gy = int(cx / 8), int(cy / 8); yy, xx = np.mgrid[:G, :G]; hm[b] = torch.maximum(hm[b], torch.tensor(np.exp(-((xx + .5 - cx / 8) ** 2 + (yy + .5 - cy / 8) ** 2) / (2 * (u / 8 * .35) ** 2)), dtype=torch.float32)); hm[b, gy, gx] = 1; J.append((b, gy, gx, u / 16, cx / 8 - gx, cy / 8 - gy, p.kind))
    p = torch.sigmoid(o[:, 0]); L = -(torch.where(hm == 1, (1 - p) ** 2 * torch.log(p + 1e-6), (1 - hm) ** 4 * p ** 2 * torch.log(1 - p + 1e-6))).sum() / len(J); j = torch.tensor(J); b, y, x = j[:, 0].long(), j[:, 1].long(), j[:, 2].long(); return L + 2 * F.l1_loss(o[b, 1:4, y, x], j[:, 3:6].float()) + .5 * F.cross_entropy(o[b, 4:, y, x], j[:, 6].long())
def find(m, x, lim=.3):
    with torch.no_grad(): o = m(tens([x]))[0]
    p = torch.sigmoid(o[0]); top = (p == F.max_pool2d(p[None, None], 3, 1, 1)[0, 0]) & (p > lim); return sorted([((gx + float(o[2, gy, gx])) * 8, (gy + float(o[3, gy, gx])) * 8, float(o[1, gy, gx]) * 16, int(o[4:, gy, gx].argmax()), float(p[gy, gx])) for gy, gx in top.nonzero().tolist()], key=lambda a: -a[4])
def cut(x, b, air=1.12): cx, cy, u = b[:3]; u *= air; M = np.float32([[S / (2 * u), 0, S / 2 - cx * S / (2 * u)], [0, S / (2 * u), S / 2 - cy * S / (2 * u)]]); return cv2.warpAffine(x, M, (S, S), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
iou = lambda a, b: (lambda w, h: max(0, w) * max(0, h) / (4 * a[2] ** 2 + 4 * b[2] ** 2 - max(0, w) * max(0, h)))(min(a[0] + a[2], b[0] + b[2]) - max(a[0] - a[2], b[0] - b[2]), min(a[1] + a[2], b[1] + b[2]) - max(a[1] - a[2], b[1] - b[2]))
if __name__ == "__main__":
    f, m = train("finder", step, Finder(), 700), eye(); r = np.random.default_rng(3); cat = 5000; V = m.look([clean(Product(NEW + i)) for i in range(cat)]); T = [scene(r, NEW, None, cat) for _ in range(250)]; n = hit = false = kind = 0; K = {k: [] for k in ("the whole photo", "the middle of the photo", "what the detector found", "the true place")}
    for x, B, P in T:
        D = find(f, x); used = set()
        for b, p in zip(B, P):
            n += 1; c = [(iou(b, d), j) for j, d in enumerate(D)]; best = max(c, default=(0, -1)); ok = best[0] > .5; hit += ok; used |= {best[1]} if ok else set(); kind += ok and D[best[1]][3] == p.kind; q = {"the whole photo": cv2.resize(x, (S, S), interpolation=cv2.INTER_AREA), "the middle of the photo": cut(x, (64, 64, 24)), "what the detector found": cut(x, D[best[1]]) if ok else None, "the true place": cut(x, b)}
            for k, y in q.items(): K[k].append(y is not None and (P and (p.id - NEW) in np.argsort(-(V @ m.look([y])[0]))[:10]))
        false += len(D) - len(used)
    print(f"250 photos with {n} objects: found {hit / n:.0%}, of these the right kind {kind / hit:.0%}, false alarms {false / len(T):.2f} per photo\n\nsearched with             | the right one of 5,000 among the first ten"); [print(f"{k:26}| {np.mean(v):.0%}") for k, v in K.items()]
    x, B, P = T[0]; print("\nfirst photo, true:", [(KIND[p.kind], round(b[0]), round(b[1])) for p, b in zip(P, B)], "\n           found:", [(KIND[d[3]], round(d[0]), round(d[1]), f"{d[4]:.2f}") for d in find(f, x)])
    for a in (.8, 1., 1.12, 1.4, 2.): print(f"   cut out {a:.2f} × as large as the object: {np.mean([(p.id - NEW) in np.argsort(-(V @ m.look([cut(x, b, a)])[0]))[:10] for x, B, P in T[:120] for b, p in zip(B, P)]):.0%}", end="")
    print()
