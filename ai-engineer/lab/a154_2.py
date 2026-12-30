# Purpose: two towers. One turns a customer (what he's bought) into a vector, the other a product (number + text). They're trained so that what fits together lies close. Then finding is only a search for the nearest vector, and that works with a million products.
import time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
from lab import embed
from market import Market, recall, shuffled, split
from a154_1 import top
class Towers(nn.Module):
    def __init__(s, items, text, d=32): super().__init__(); s.id, s.text = nn.Embedding(items, d), torch.tensor(text); s.word = nn.Linear(text.shape[1], d); s.item = nn.Sequential(nn.Linear(2 * d, 64), nn.ReLU(), nn.Linear(64, d)); s.user = nn.Sequential(nn.Linear(d, 64), nn.ReLU(), nn.Linear(64, d)); nn.init.normal_(s.id.weight, 0, .1)
    def product(s, i): return F.normalize(s.item(torch.cat([s.id(i), s.word(s.text[i])], -1)), dim=-1)
    def customer(s, H, V): return F.normalize(s.user(V[H].mean(1)), dim=-1)          # the average of what he's bought, then a small net
def train(M, tr, text, fair=True, steps=2000, seed=0, heat=.12):
    torch.manual_seed(seed); r = np.random.default_rng(seed); w = tr.shape[1]; T = Towers(M.I, text); o = torch.optim.Adam(T.parameters(), 3e-3); often = torch.tensor(np.log(np.bincount(tr.ravel(), minlength=M.I) + 1.), dtype=torch.float32)
    for _ in range(steps):
        u = r.integers(0, M.U, 512); k = r.integers(0, tr.shape[1], 512); goal = tr[u, k]; rest = tr[u][np.arange(w) != k[:, None]].reshape(512, w - 1); V = T.product(torch.arange(M.I)); z = T.customer(torch.tensor(rest), V) @ V[goal].T / heat          # the other 511 products in the batch are the wrong answers
        if fair: z = z - often[goal]          # best-sellers are often in the batch as a wrong answer: calculate that out
        same = torch.tensor(goal[None] == goal[:, None]) & ~torch.eye(512, dtype=torch.bool); loss = F.cross_entropy(z.masked_fill(same, -1e9), torch.arange(512)); o.zero_grad(); loss.backward(); o.step()
    with torch.no_grad(): V = T.product(torch.arange(M.I)); return T, T.customer(torch.tensor(tr), V).numpy(), V.numpy()
if __name__ == "__main__":
    M = Market(); tr, te = split(shuffled(M.buys())); text = embed(M.text)
    for n, f in (("wrong answers from the batch", False), ("the same, how often calculated out", True)): t = time.time(); T, U, V = train(M, tr, text, f); print(f"{n:36} | {recall(top(U @ V.T, tr), te):.1%} of the hidden purchases among 20 | trained in {time.time() - t:.0f} s")
    r = np.random.default_rng(0); big = r.normal(size=(1_000_000, 32)).astype(np.float32); big /= np.linalg.norm(big, axis=1, keepdims=True); t = time.time(); [np.argpartition(-(big @ u), 200)[:200] for u in U[:20]]; a = (time.time() - t) / 20
    print(f"\n1 million products, look at every single one: {a * 1000:.0f} ms per customer; with an index as in topic 57 about 1 ms. A new purchase → only the customer's vector is new, the products stay")
