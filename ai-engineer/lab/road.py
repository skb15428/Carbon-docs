# road.py: small drawn camera pictures from the road, 32 × 32, as they'd be cut out of a car's camera: nearly always cars, now and then a cow. Day, dusk, rain, blur. Plus a small network that says what it is. Used by case study A32.
import cv2, numpy as np, torch, torch.nn as nn, torch.nn.functional as F, os
CLASS = ["car", "truck", "motorbike", "person", "cyclist", "cone", "cow", "lost tyre"]; SHARE = np.array([.70, .12, .085, .06, .03, .004, .0007, .0003]); SHARE = SHARE / SHARE.sum(); S = 32; torch.set_num_threads(2); DIR = os.environ.get("LAB_MODELS", ".") + "/cache"
def draw(k, r, hard=None):          # → (picture, how hard it is to see: 0 good … 1 bad)
    d = r.beta(1.2, 3) if hard is None else hard; x = np.zeros((S, S, 3), np.uint8); g = int(r.integers(95, 150)); x[:14] = (190, 205, 225); x[14:] = (g, g, g); cv2.line(x, (int(r.integers(0, S)), S), (int(r.integers(8, 24)), 14), (225, 225, 225), 1); c = tuple(int(v) for v in r.integers(30, 235, 3)); q = lambda a: int(round(a)); u = r.uniform(.75, 1.15); X, Y = 16 + r.normal(0, 2), 17 + r.normal(0, 1.5); R = lambda col, a, b, w, h: cv2.rectangle(x, (q(X + a * u), q(Y + b * u)), (q(X + (a + w) * u), q(Y + (b + h) * u)), col, -1); O = lambda col, a, b, rad, th=-1: cv2.circle(x, (q(X + a * u), q(Y + b * u)), max(1, q(rad * u)), col, th, cv2.LINE_AA); bl = (25, 25, 25); skin = (205, 160, 125)
    if k == 0: R(c, -11, -1, 22, 7); R(c, -7, -6, 13, 6); R((160, 200, 220), -5, -5, 9, 4); O(bl, -7, 6, 3); O(bl, 7, 6, 3)
    elif k == 1: R(c, -13, -11, 18, 17); R((200, 200, 200), 6, -5, 7, 11); O(bl, -9, 7, 3); O(bl, 9, 7, 3)
    elif k == 2: O(bl, -6, 5, 4, 2); O(bl, 6, 5, 4, 2); R(c, -5, -1, 10, 4); R((60, 60, 90), -2, -9, 5, 8); O((40, 40, 160), 0, -11, 3)
    elif k == 3: R(c, -3, -5, 6, 9); R((50, 50, 80), -3, 4, 2, 7); R((50, 50, 80), 1, 4, 2, 7); O(skin, 0, -8, 3)
    elif k == 4: O(bl, -6, 6, 4, 1); O(bl, 6, 6, 4, 1); cv2.line(x, (q(X - 6 * u), q(Y + 6 * u)), (q(X + 4 * u), q(Y)), c, 1); R(c, -2, -7, 5, 8); O(skin, 1, -10, 3)
    elif k == 5: cv2.fillPoly(x, [np.array([[q(X), q(Y - 9 * u)], [q(X + 5 * u), q(Y + 8 * u)], [q(X - 5 * u), q(Y + 8 * u)]])], (235, 110, 30), cv2.LINE_AA); R((250, 250, 250), -3, 0, 6, 3)
    elif k == 6: b = [(235, 230, 220), (120, 80, 50), (60, 50, 45)][r.integers(3)]; R(b, -10, -4, 16, 8); R(b, 5, -8, 6, 6); [R(b, a, 4, 2, 6) for a in (-9, -4, 1, 4)]; R(bl, -5, -3, 4, 3)
    else: O((35, 35, 35), 0, 5, 6, 3); O((60, 60, 60), 0, 5, 3, 1)
    if r.random() < .5: x = x[:, ::-1].copy()
    x = x.astype(np.float32); x = x * (1 - .8 * d) + r.normal(0, 4 + 16 * d, x.shape) + 8 * d; x = cv2.GaussianBlur(x, (0, 0), .3 + 1.4 * d)
    if r.random() < .35 * d + .05: a = int(r.integers(4, 14)); x[:, :a] = 60 + r.normal(0, 8)          # something in front of it
    return np.clip(x, 0, 255).astype(np.uint8), d
def heap(n, seed, share=SHARE): r = np.random.default_rng(seed); y = r.choice(8, n, p=share); D = [draw(k, r) for k in y]; return np.array([a for a, _ in D]), y, np.array([d for _, d in D])
class Net(nn.Module):
    def __init__(s, w=16): super().__init__(); c = lambda a, b: nn.Sequential(nn.Conv2d(a, b, 3, 2, 1), nn.BatchNorm2d(b), nn.ReLU()); s.b = nn.Sequential(c(3, w), c(w, 2 * w), c(2 * w, 3 * w), nn.Flatten(), nn.Linear(3 * w * 16, 64)); s.o = nn.Linear(64, 8)
    def forward(s, x): return s.o(F.relu(s.b(x)))
tens = lambda X: torch.tensor(np.asarray(X), dtype=torch.float32).permute(0, 3, 1, 2) / 127.5 - 1
def teach(X, y, steps=500, even=True, seed=0, w=16, B=96):          # even: rare kinds are drawn more often (square root)
    torch.manual_seed(seed); m = Net(w); o = torch.optim.AdamW(m.parameters(), 3e-3); X = tens(X); y = torch.tensor(np.asarray(y)); n = torch.bincount(y, minlength=8).float().clamp(min=1); p = (1 / n ** .5)[y] if even else torch.ones(len(y)); sch = torch.optim.lr_scheduler.OneCycleLR(o, 6e-3, total_steps=steps)
    for _ in range(steps): j = torch.multinomial(p, B, replacement=True); o.zero_grad(); F.cross_entropy(m(X[j]), y[j]).backward(); o.step(); sch.step()
    return m.eval()
def look(m, X, B=2048):
    with torch.no_grad(): f = [m.b(tens(X[i:i + B])) for i in range(0, len(X), B)]; f = torch.cat(f); return torch.softmax(m.o(F.relu(f)), 1).numpy(), F.normalize(f, dim=1).numpy()
