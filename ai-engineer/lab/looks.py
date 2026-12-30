# looks.py: drawn furniture and crockery: every product has a shape, two colours and a pattern of its own, and can be drawn as a clean shop picture or as it looks in a phone photo (turned, dark, blurred, half covered). Plus a small network that turns a picture into 64 numbers. Used by case study A31.
import cv2, numpy as np, os, torch, torch.nn as nn, torch.nn.functional as F
KIND = ["lamp", "vase", "mug", "chair", "clock", "pot"]; HUE = {"red": 0, "orange": 14, "yellow": 27, "green": 60, "blue": 108, "purple": 135, "pink": 165, "grey": -1}; S = 48; torch.set_num_threads(2); DIR = os.environ.get("LAB_MODELS", ".") + "/cache"
def colour(name, r, v=None): h = HUE[name]; c = np.uint8([[[max(h, 0), 0 if h < 0 else int(r.integers(130, 230)), int(v or r.integers(110, 240))]]]); return tuple(int(x) for x in cv2.cvtColor(c, cv2.COLOR_HSV2RGB)[0, 0])
class Product:
    def __init__(s, id, hue=None): r = np.random.default_rng(id + 7); s.id, s.kind = id, int(r.integers(6)); names = list(HUE); s.name = names[r.integers(8)]; s.f = r.random(6); s.two = names[r.integers(8)]; s.stripes = int(r.integers(4)); s.seed = int(r.integers(1 << 30)); s.name = hue or s.name
    def paint(s, img, cx, cy, u):          # draws itself with its centre at (cx, cy), u = half its size
        r = np.random.default_rng(s.seed); a, b, f = colour(s.name, r), colour(s.two, r), s.f; P = lambda *p: np.array([[cx + x * u, cy + y * u] for x, y in p], np.int32); poly = lambda c, *p: cv2.fillPoly(img, [P(*p)], c, cv2.LINE_AA); R = lambda c, x, y, X, Y: poly(c, (x, y), (X, y), (X, Y), (x, Y))
        if s.kind == 0: w = .35 + .5 * f[0]; t = w * (.3 + .6 * f[1]); R(b, -.07, -.1, .07, .85); poly(b, (-.25 - .3 * f[2], .95), (.25 + .3 * f[2], .95), (.12, .8), (-.12, .8)); body = [(-t, -.9), (t, -.9), (w, -.05), (-w, -.05)]
        elif s.kind == 1: w = .3 + .4 * f[0]; n = .12 + .25 * f[1]; h = -.2 + .5 * f[2]; body = [(-n, -.9), (n, -.9), (n * .8, -.6), (w, h), (w * .5, .9), (-w * .5, .9), (-w, h), (-n * .8, -.6)]
        elif s.kind == 2: w = .35 + .25 * f[0]; h = .4 + .4 * f[1]; cv2.ellipse(img, (int(cx + w * u), int(cy + .05 * u)), (int((.2 + .15 * f[2]) * u), int(h * .6 * u)), 0, -90, 90, b, max(1, int(.12 * u)), cv2.LINE_AA); body = [(-w, -h), (w, -h), (w * (.7 + .3 * f[3]), h), (-w * (.7 + .3 * f[3]), h)]
        elif s.kind == 3: w = .4 + .25 * f[0]; q = -.9 + .3 * f[1]; [R(b, x - .05, .15, x + .05, .95) for x in (-w + .06, w - .06)]; body = [(-w, q), (w * (.2 + .8 * f[2]), q), (w * (.2 + .8 * f[2]), .0), (w, .0), (w, .2), (-w, .2)]
        elif s.kind == 4: n = 4 + int(f[0] * 5) * (f[1] > .3) + 20 * (f[1] <= .3); body = [(.85 * np.cos(2 * np.pi * i / n + .4), .85 * np.sin(2 * np.pi * i / n + .4)) for i in range(n)]
        else: w = .4 + .35 * f[0]; [cv2.line(img, (int(cx), int(cy)), (int(cx + x * u), int(cy - (.6 + .3 * f[1]) * u)), (70, 140, 70), max(1, int(.1 * u)), cv2.LINE_AA) for x in np.linspace(-.7, .7, 3 + int(f[2] * 4))]; body = [(-w, 0), (w, 0), (w * (.6 + .3 * f[3]), .9), (-w * (.6 + .3 * f[3]), .9)]
        poly(a, *body); m = np.zeros(img.shape[:2], np.uint8); cv2.fillPoly(m, [P(*body)], 1)
        for i in range(s.stripes): y = cy + (-.75 + 1.4 * (i + .5) / s.stripes + .2 * f[4] - .1) * u; k = np.zeros_like(m); cv2.rectangle(k, (0, int(y)), (img.shape[1], int(y + max(1, (.06 + .12 * f[5]) * u))), 1, -1); img[(k & m) > 0] = b
        if s.kind == 4: cv2.line(img, (int(cx), int(cy)), (int(cx), int(cy - .55 * u)), (20, 20, 20), max(1, int(.08 * u))); cv2.line(img, (int(cx), int(cy)), (int(cx + .4 * u), int(cy)), (20, 20, 20), max(1, int(.08 * u)))
        return img
def clean(p, size=S): return p.paint(np.full((size, size, 3), 250, np.uint8), size / 2, size / 2, size * .46)
def spoil(x, r, turn=14): h, w = x.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), r.normal(0, turn / 2), r.uniform(.85, 1.1)); x = cv2.warpAffine(x, M, (w, h), borderMode=cv2.BORDER_REPLICATE).astype(np.float32); x = x * r.uniform(.55, 1.15) * (1 + r.normal(0, .07, 3)) + r.normal(0, 7, x.shape); x = np.clip(x, 0, 255).astype(np.uint8); return cv2.GaussianBlur(x, (0, 0), r.uniform(.3, 1.1))          # crooked, dark, tinted, noisy, blurred
def wall(h, w, r): a, b = (np.array(colour(list(HUE)[r.integers(8)], r, int(r.integers(90, 220))), np.float32) for _ in "ab"); g = np.linspace(0, 1, h)[:, None, None]; x = (a * .5 + 110) * (1 - g) + (b * .4 + 90) * g; x = np.repeat(x, w, 1); k = int(r.integers(6, 24)); x[:, ::k] *= .9; return np.clip(x, 0, 255).astype(np.uint8)
def shot(p, r, size=S):          # what's left of a phone photo when the object's been cut out: a wall behind it, off centre, perhaps covered
    x = wall(size, size, r); p.paint(x, size / 2 + r.normal(0, 2), size / 2 + r.normal(0, 2), size * r.uniform(.36, .48))
    if r.random() < .3: k = int(size * r.uniform(.1, .3)); c = colour(list(HUE)[r.integers(8)], r); (cv2.rectangle(x, (0, 0), (k, size), c, -1) if r.random() < .5 else cv2.rectangle(x, (0, size - k), (size, size), c, -1))
    return spoil(x, r)
def tens(X): return torch.tensor(np.asarray(X), dtype=torch.float32).permute(0, 3, 1, 2) / 127.5 - 1
class Eye(nn.Module):          # picture → 64 numbers of length 1
    def __init__(s, d=64, out=0, w=24): super().__init__(); c = lambda a, b: nn.Sequential(nn.Conv2d(a, b, 3, 2, 1), nn.BatchNorm2d(b), nn.ReLU(), nn.Conv2d(b, b, 3, 1, 1), nn.BatchNorm2d(b), nn.ReLU()); s.b = nn.Sequential(c(3, w), c(w, 2 * w), c(2 * w, 4 * w), nn.Flatten()); s.l = nn.Linear(4 * w * 36, d); s.o = nn.Linear(d, out) if out else None
    def forward(s, x): return F.normalize(s.l(s.b(x)), dim=1)
    def look(s, X, B=512):
        s.eval()
        with torch.no_grad(): return torch.cat([s(tens(X[i:i + B])) for i in range(0, len(X), B)]).numpy()
def train(name, step, m, n, lr=2e-3):          # trained once, then from the disk
    p = f"{DIR}/looks-{name}.pt"
    if not os.path.exists(p):
        torch.manual_seed(0); o = torch.optim.Adam(m.parameters(), lr); r = np.random.default_rng(1); m.train(); sch = torch.optim.lr_scheduler.CosineAnnealingLR(o, n)
        for i in range(n): o.zero_grad(); step(m, r, i).backward(); o.step(); sch.step()
        os.makedirs(DIR, exist_ok=True); torch.save(m.state_dict(), p)
    m.load_state_dict(torch.load(p)); return m.eval()
NEW = 100_000          # products with a number from here on are never seen in training
def pairs(m, r, i, B=128, t=.08, old=None): I = r.choice(20_000, B, replace=False); P = [Product(int(k)) for k in I]; a, b = m(tens([spoil(clean(p), r, 4) if r.random() < .3 else clean(p) for p in P])), m(tens([shot(p, r) for p in P])); L = a @ b.T / t; y = torch.arange(B); return (F.cross_entropy(L, y) + F.cross_entropy(L.T, y)) / 2          # the shop picture and the photo of the same product belong together, all the others in the batch don't
def eye(): return train("pairs", pairs, Eye(), 1400)
