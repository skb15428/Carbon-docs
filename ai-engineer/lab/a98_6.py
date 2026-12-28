# Purpose: two typical mistakes and what helps. Counting: a small vision transformer learns to count circles (1 to 9); how often is it right with few and with many, and what if it counts in four pieces? Small print: the whole page at once, or in pieces?
import cv2, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from a98_1 import ViT
from pics import many, tensor
torch.manual_seed(0); torch.set_num_threads(2)
def sample(n, seed, lo=1, hi=9, size=48): r = np.random.default_rng(seed); k = r.integers(lo, hi + 1, n); return tensor([many(r, int(c), size) for c in k]), torch.tensor(k)
def train(steps=1500, B=128): m = ViT(8, 48, 96, 2, 10); X, Y = sample(12000, 0, 0, 9); o = torch.optim.AdamW(m.parameters(), 1.5e-3); [(F.cross_entropy(m(X[j]), Y[j]).backward(), o.step(), o.zero_grad(), [g.__setitem__("lr", 1.5e-3 * (1 - i / steps)) for g in o.param_groups]) for i in range(steps) for j in [torch.randint(0, len(X), (B,))]]; return m.eval()
def blobs(x): g = ((x.permute(1, 2, 0).numpy() + 1) * 127.5).astype(np.uint8); return cv2.connectedComponents((g[..., 0] < 150).astype(np.uint8), connectivity=4)[0] - 1          # no model: count connected dark patches
if __name__ == "__main__":
    m = train(); X, Y = sample(3000, 1)
    with torch.no_grad(): P = m(X).argmax(1); big = [(many(np.random.default_rng([k, i]), k, 96), k) for k in (12, 20, 30) for i in range(60)]
    print("circles in the picture:   " + " | ".join(f"{k:4}" for k in range(1, 10))); print("tiny model right:         " + " | ".join(f"{(P[Y == k] == k).float().mean():4.0%}" for k in range(1, 10))); print("off by, on average:       " + " | ".join(f"{(P[Y == k] - k).abs().float().mean():4.1f}" for k in range(1, 10))); print(f"program (connected blobs): {np.mean([blobs(x) == int(y) for x, y in zip(X[:600], Y[:600])]):.0%} right")
    print("\n12, 20, 30 circles in a picture twice as wide and high: shrunk to fit, or in four pieces, counted one by one")
    with torch.no_grad():
        for k in (12, 20, 30):
            I = [i for i, c in big if c == k]; whole = m(tensor([cv2.resize(i, (48, 48), interpolation=cv2.INTER_AREA) for i in I])).argmax(1).float(); four = sum(m(tensor([i[a:a + 48, b:b + 48] for i in I])).argmax(1).float() for a in (0, 48) for b in (0, 48)); prog = np.mean([blobs(tensor([i])[0]) == k for i in I]); print(f"  {k}: whole {whole.mean():4.1f} on average | in pieces {four.mean():4.1f}, off by {(four - k).abs().mean():.1f} | program right in {prog:.0%}")
    from a98_4 import page, numbers_right, read; img, T = page(6, 200); h = img.shape[0]; small = cv2.resize(img, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); got = " ".join(read(img[a:a + h // 4 + 40]) for a in range(0, h, h // 4)); want = [n for t in T for n in t.replace("Item", "").replace("Qty", "").replace("Rs", "").split()]
    print(f"\nsmall print (6 points): whole page at 100 dpi, 1,260 tokens: {numbers_right(small, T):.0%} | four strips at 200 dpi, 5,040 tokens: {sum(n in got.split() for n in want) / len(want):.0%}")
