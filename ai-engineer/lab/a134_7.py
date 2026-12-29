# Purpose: solution to the exercise: a training step with several workers, accumulation and the right average, however many answer tokens each part has.
import torch, torch.nn.functional as F
from tune import Net, batch, make
def step(m, D, workers, small):          # D: all the examples; every worker goes through its share in small groups
    G, n = None, 0
    for w in range(workers):          # in reality at the same time on several cards
        m.zero_grad(); mine = D[w::workers]
        for i in range(0, len(mine), small): x, y = batch(mine[i:i + small]); F.cross_entropy(m(x).flatten(0, 1), y.flatten(), ignore_index=-100, reduction="sum").backward(); n += int((y != -100).sum())
        g = torch.cat([p.grad.flatten() for p in m.parameters()]); G = g if G is None else G + g          # all-reduce: sums, not averages
    return G / n, n          # divide once, at the end, by all the tokens
if __name__ == "__main__":
    m, D = Net(), make(24, 1); D[3] = (D[3][0], "{}"); ref, n = step(m, D, 1, 24); print(f"one worker, one group of 24: {n} answer tokens")
    for w, s in ((1, 4), (3, 8), (3, 2), (8, 1)): g, k = step(m, D, w, s); d = float((g - ref).abs().max()); print(f"{w} workers, small groups of {s}: largest difference {d:.1e}"); assert d < 1e-5 and k == n
