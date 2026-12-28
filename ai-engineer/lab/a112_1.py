# Purpose: cut one layer into four pieces and spread it over four cards (tensor parallelism). Each card has a quarter of the columns, calculates by itself, and at the end the parts are put together. Is the result the same? And how much has to go over the cable?
import numpy as np
r = np.random.default_rng(0); D, FF, HEADS, T = 256, 1024, 8, 32; HD = D // HEADS
W = dict(q=r.normal(size=(D, D)), k=r.normal(size=(D, D)), v=r.normal(size=(D, D)), o=r.normal(size=(D, D)), up=r.normal(size=(D, FF)), down=r.normal(size=(FF, D))); W = {k: w / D ** .5 for k, w in W.items()}; soft = lambda z: (lambda e: e / e.sum(-1, keepdims=True))(np.exp(z - z.max(-1, keepdims=True)))
def attention(x, w, heads): f = lambda m: (x @ m).reshape(T, heads, HD).transpose(1, 0, 2); q, k, v = f(w["q"]), f(w["k"]), f(w["v"]); return (soft(q @ k.transpose(0, 2, 1) / HD ** .5) @ v).transpose(1, 0, 2).reshape(T, heads * HD) @ w["o"]
def layer(x): h = x + attention(x, W, HEADS); return h + np.maximum(h @ W["up"], 0) @ W["down"]
def cut(n): c, f = D // n, FF // n; return [dict(**{k: W[k][:, i * c:(i + 1) * c] for k in "qkv"}, o=W["o"][i * c:(i + 1) * c], up=W["up"][:, i * f:(i + 1) * f], down=W["down"][i * f:(i + 1) * f]) for i in range(n)]          # each card: some of the heads, some of the feed-forward neurons
def spread(x, n):
    cards = cut(n); sent = 0; add = lambda parts: sum(parts)          # all-reduce: everybody gets the sum of the parts
    h = x + add([attention(x, c, HEADS // n) for c in cards]); sent += x.size; y = h + add([np.maximum(h @ c["up"], 0) @ c["down"] for c in cards]); return y, sent + x.size, sum(w.size for w in cards[0].values())
if __name__ == "__main__":
    x = r.normal(size=(T, D)); a = layer(x); print("cards | largest deviation | weights per card | numbers over the cable per token and layer")
    for n in (1, 2, 4, 8): b, s, w = spread(x, n); print(f"{n:5} | {np.abs(a - b).max():17.0e} | {w:16,} | {0 if n == 1 else s // T:,} (two sums of width {D})")
    print("\n70B model: 80 layers × 2 sums × 8,192 numbers × 2 bytes =", f"{80 * 2 * 8192 * 2 / 1e6:.1f} MB per token, in 160 little trips")
