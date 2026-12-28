# Purpose: a vision transformer in miniature. The picture is cut into square patches, each patch becomes a token, and from there on it's a normal transformer. Measured: how large should the patches be, and what happens without the numbers for the place?
import time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from pics import COLOURS, SHAPES, one, tensor
torch.manual_seed(0); torch.set_num_threads(2)
def patches(x, p): b, c, h, w = x.shape; return x.reshape(b, c, h // p, p, w // p, p).permute(0, 2, 4, 1, 3, 5).reshape(b, (h // p) * (w // p), c * p * p)          # (pictures, tokens, numbers per token)
class ViT(nn.Module):
    def __init__(s, p=8, size=32, d=64, layers=2, out=16, place=True):
        super().__init__(); s.p = p; n = (size // p) ** 2; s.inp = nn.Linear(3 * p * p, d); s.place = nn.Parameter(torch.randn(1, n, d) * .02) if place else 0.
        s.body = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, 4, 2 * d, 0., batch_first=True, norm_first=True), layers, enable_nested_tensor=False); s.out = nn.Linear(d, out)
    def tokens(s, x): return s.body(s.inp(patches(x, s.p)) + s.place)
    def forward(s, x): return s.out(s.tokens(x).mean(1))
def data(n, seed, where=False):
    r = np.random.default_rng(seed); I = [one(r) for _ in range(n)]; X = tensor([i for i, *_ in I])
    if where: return X, torch.tensor([int(np.argwhere((i != 245).any(-1)).mean(0)[1] > 15.5) + 2 * int(np.argwhere((i != 245).any(-1)).mean(0)[0] > 15.5) for i, *_ in I])          # which quarter of the picture is it in?
    return X, torch.tensor([SHAPES.index(s) * 4 + list(COLOURS).index(c) for _, s, c in I])
def train(net, X, Y, steps=500, lr=2e-3):
    o = torch.optim.AdamW(net.parameters(), lr)
    for i in range(steps): j = torch.randint(0, len(X), (128,)); F.cross_entropy(net(X[j]), Y[j]).backward(); o.step(); o.zero_grad(); [g.__setitem__("lr", lr * (1 - i / steps)) for g in o.param_groups]
    return net
def right(net, X, Y): net.eval(); return float((net(X).argmax(1) == Y).float().mean())
if __name__ == "__main__":
    X, Y = data(6000, 0); Xt, Yt = data(1000, 1); print(f"a picture of 32 × 32 pixels = {32 * 32 * 3:,} numbers; the task: which of 16 (4 shapes × 4 colours)?\n\npatch    | tokens | numbers per token | right | seconds for training")
    for p in (32, 16, 8, 4): t = time.time(); n = train(ViT(p), X, Y); print(f"{p:2} × {p:2}  | {(32 // p) ** 2:6} | {3 * p * p:17,} | {right(n, Xt, Yt):5.0%} | {time.time() - t:.0f}")
    X, Y = data(6000, 2, True); Xt, Yt = data(1000, 3, True); print("\nanother question: in which quarter of the picture is the shape? (chance 25%)")
    for n in (True, False): print(f"  {'with' if n else 'without'} numbers for the place: {right(train(ViT(8, out=4, place=n), X, Y), Xt, Yt):.0%}")
    print("\nlarge pictures: " + ", ".join(f"{s} × {s} with patches of {p}: {(s // p) ** 2:,} tokens" for s, p in ((224, 16), (448, 14), (1024, 16))))
