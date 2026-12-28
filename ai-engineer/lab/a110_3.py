# Purpose: how often are the guesses right? Our own “large” model (2.2 million weights) writes Python files, three helpers guess: a tiny model (0.2 million), looking it up in the text, and always the most frequent token. Hit rate for guess 1, 2, 3 …, and how it depends on the text.
import torch
from a110_1 import guess
from spec import CTX, corpus, large, tiny
@torch.no_grad()
def alone(L, x, n):          # what the large one writes, always the most likely token
    for _ in range(n): x = torch.cat([x, L(x[:, -CTX:])[:, -1].argmax(-1, keepdim=True)], 1)
    return x
@torch.no_grad()
def hits(draft, X, start, K=8):          # at every place: how many guesses in a row are right?
    out = []
    for p in range(start, X.shape[1] - K, 3): g = draft(X[:, :p], K); out.append((g == X[:, p:p + K]).long().cumprod(1))
    return torch.cat(out).float()
def model(S):
    def f(x, K):
        for _ in range(K): x = torch.cat([x, S(x[:, -CTX:])[:, -1].argmax(-1, keepdim=True)], 1)
        return x[:, -K:]
    return f
def lookup(x, K): return torch.tensor([(lambda g: (g + [0] * K)[:K])(guess(r, K)) for r in x.tolist()])
if __name__ == "__main__":
    t, a, b = corpus(); L, S = large(), tiny(); torch.manual_seed(0); P = torch.stack([b[i:i + 64] for i in torch.randint(0, len(b) - 64, (48,)).tolist()]); X = alone(L, P, 64); D = {"tiny model": model(S), "look it up in the text": lookup, "always “,”": lambda x, K: torch.full((len(x), K), t.encode(",").ids[0])}
    print("the first k guesses are all right\n" + f"{'':24} |   1 |   2 |   3 |   4 |   8 | right in a row on average"); H = {}
    for n, f in D.items(): h = H[n] = hits(f, X, 64); print(f"{n:24} | " + " | ".join(f"{h[:, k - 1].mean():3.0%}" for k in (1, 2, 3, 4, 8)) + f" | {h.sum(1).mean():.1f}")
    h = H["tiny model"].sum(1).view(-1, len(P)).mean(0); i, j = int(h.argmax()), int(h.argmin()); s = lambda k: t.decode(X[k, 64:110].tolist()).replace("\n", "⏎")[:90]; print(f"\neasiest text ({h[i]:.1f} in a row): {s(i)}\nhardest ({h[j]:.1f}): {s(j)}")
    r = torch.cumsum(torch.softmax(L(P)[:, -1] / .8, -1), 1); print("\nwith temperature: overlap of the two distributions (= hit rate for the first guess)"); [print(f"  temperature {T}: {torch.minimum(torch.softmax(L(P) / T, -1), torch.softmax(S(P) / T, -1)).sum(-1).mean():.0%}") for T in (.3, .7, 1., 1.5)]
