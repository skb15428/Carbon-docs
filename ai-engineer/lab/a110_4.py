# Purpose: helpers that sit inside the large model. Medusa: additional heads guess the tokens after the next one directly from the large model's last thought. EAGLE: a small layer thinks the large one's thoughts ahead. Compared with the tiny separate model: hit rates, size, time for four guesses.
import time, torch
from a110_3 import alone, model
from spec import CTX, corpus, heads, large, size, tiny
@torch.no_grad()
def rates(L, X, S, M, E, K=4):          # in a row right for guess 1 … 4. The large model has just written token p; the helpers guess p + 1 …
    W, out = L.e.weight, {"tiny model": [], "Medusa": [], "EAGLE": []}
    for p in range(70, X.shape[1] - K - 1, 3):
        x = X[:, max(0, p - CTX + 1):p]; h = L.hidden(x); T = X[:, p + 1:p + 1 + K]; new = X[:, p:p + 1]          # new: the token the large one has just chosen for certain
        out["tiny model"].append(model(S)(X[:, :p + 1], K) == T); out["Medusa"].append(torch.stack([z.argmax(-1) for z in M(h[:, -1], W)], 1) == T); H, e, g = h, torch.cat([L.e(x[:, 1:]), L.e(new)], 1), []
        for _ in range(K): f = E(H, e); y = (f[:, -1] @ W.T).argmax(-1, keepdim=True); g.append(y); H = torch.cat([H, f[:, -1:]], 1); e = torch.cat([e, L.e(y)], 1)
        out["EAGLE"].append(torch.cat(g, 1) == T)
    return {k: torch.cat(v).long().cumprod(1).float() for k, v in out.items()}
if __name__ == "__main__":
    t, a, b = corpus(); L, S = large(), tiny(); M, E = heads(L); torch.manual_seed(0); P = torch.stack([b[i:i + 64] for i in torch.randint(0, len(b) - 64, (48,)).tolist()]); X = alone(L, P, 64); R = rates(L, X, S, M, E); n = {"tiny model": size(S), "Medusa": size(M), "EAGLE": size(E)}
    print(f"large model: {size(L):,} weights\nhelper     | weights | first k guesses all right: 1 |   2 |   3 |   4 | tokens per round (+1)"); [print(f"{k:10} | {n[k]:7,} | {v[:, 0].mean():28.0%} | {v[:, 1].mean():3.0%} | {v[:, 2].mean():3.0%} | {v[:, 3].mean():3.0%} | {1 + v.sum(1).mean():.2f}") for k, v in R.items()]
