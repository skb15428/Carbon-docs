# Purpose: 64 numbers in which the same lamp in the shop picture and in a dark, crooked phone photo comes out nearly the same, and another lamp differently. Pixels, colours, a network that knows kinds, and one that learns from pairs: which finds the product among 5,000 it's never seen?
import numpy as np, cv2, torch, torch.nn.functional as F
from looks import *
def kinds(m, r, i, B=128): P = [Product(int(k)) for k in r.choice(20_000, B, replace=False)]; X = tens([shot(p, r) if r.random() < .5 else clean(p) for p in P]); return F.cross_entropy(m.o(m(X)) * 12, torch.tensor([p.kind for p in P]))
def hist(X): return np.array([(lambda h: h / np.linalg.norm(h))(np.sqrt(cv2.calcHist([cv2.cvtColor(x, cv2.COLOR_RGB2HSV)[10:38, 10:38].copy()], [0, 1, 2], None, [12, 4, 4], [0, 180, 0, 256, 0, 256]).ravel())) for x in X])
if __name__ == "__main__":
    r = np.random.default_rng(5); P = [Product(NEW + i) for i in range(5000)]; shop = [clean(p) for p in P]; Q = r.choice(5000, 600, replace=False); easy = [spoil(clean(P[q]), r, 4) for q in Q]; hard = [shot(P[q], r) for q in Q]; flat = lambda X: (lambda Z: Z / np.linalg.norm(Z, axis=1, keepdims=True))(np.asarray(X, np.float32)[:, ::2, ::2].reshape(len(X), -1) - 128)
    k = train("kinds", kinds, Eye(out=6), 500); m = eye(); f = {"pixels compared": flat, "colours counted": hist, "network that has learned the 6 kinds": k.look, "network that has learned from pairs": m.look}
    print("5,000 products never seen, 600 photos  | nearly the shop picture: 1st place, first ten | phone photo: 1st place, first ten")
    for n, g in f.items(): V = g(shop); R = [[np.mean([(np.argsort(-(V @ v))[:t] == q).any() for v, q in zip(g(X), Q)]) for t in (1, 10)] for X in (easy, hard)]; print(f"{n:39}| {R[0][0]:27.0%}, {R[0][1]:4.0%}             | {R[1][0]:15.0%}, {R[1][1]:.0%}")
    V, H = m.look(shop), m.look(hard); a = np.array([v @ V[q] for v, q in zip(H, Q)]); b = np.array([np.sort(np.delete(V @ v, q))[-1] for v, q in zip(H, Q)]); print(f"\nhow alike: the right one {np.median(a):.2f}, the best wrong one {np.median(b):.2f}")
    for n, d in (("kind right", lambda i, q: P[i].kind == P[q].kind), ("main colour right", lambda i, q: P[i].name == P[q].name)): print(f"   among the first ten: {n} {np.mean([d(i, q) for v, q in zip(H, Q) for i in np.argsort(-(V @ v))[:10]]):.0%}")
