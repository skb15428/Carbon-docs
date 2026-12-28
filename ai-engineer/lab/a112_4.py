# Purpose: a model with experts (MoE) over 8 cards: each has some of the 64 experts. Each token goes to 4 of them. If some experts are popular, their card gets more work, and all the others wait. How much, and what do copies of the popular experts help?
import numpy as np
def popularity(E=64, skew=.6, seed=0): r = np.random.default_rng(seed); p = 1 / np.arange(1, E + 1) ** skew; return r.permutation(p / p.sum())
def spread(p, cards, extra=0):          # who lies where: each expert once, plus `extra` copies of those with the most work per copy; then hand out, heaviest first, always to the card with the least work
    copies = np.ones(len(p), int)
    for _ in range(extra): copies[np.argmax(p / copies)] += 1
    items = sorted(((p[e] / copies[e], e) for e in range(len(p)) for _ in range(copies[e])), reverse=True); load, n, where, room = np.zeros(cards), np.zeros(cards, int), {}, int(np.ceil(len(items) / cards))
    for w, e in items: c = min((c for c in range(cards) if n[c] < room), key=lambda c: load[c]); load[c] += w; n[c] += 1; where.setdefault(e, []).append(c)
    return where
def wait(tokens, p, where, cards, rounds=400, k=4, seed=1):          # busiest card ÷ average
    r = np.random.default_rng(seed); out = []
    for _ in range(rounds):
        n = r.multinomial(tokens * k, p); load = np.zeros(cards)
        for e, m in enumerate(n): load[where[e]] += m / len(where[e])
        out.append(load.max() / load.mean())
    return np.mean(out)
if __name__ == "__main__":
    p = popularity(); print(f"64 experts, the most popular gets {p.max():.1%} of the work, the least {p.min():.2%}\nbusiest card ÷ average (1.00 = perfect), 8 cards\n{'':42} | 16 tokens | 256 | 4,096 at the same time")
    naive = {e: [e // 8] for e in range(64)}
    for n, w in (("experts in order", naive), ("heavy and light ones mixed", spread(p, 8)), ("+ 8 copies of the most popular", spread(p, 8, 8)), ("+ 16 copies", spread(p, 8, 16))): print(f"{n:42} | " + " | ".join(f"{wait(t, p, w, 8):9.2f}" if t == 16 else f"{wait(t, p, w, 8):4.2f}" for t in (16, 256, 4096)))
    print(f"\nwhat does it bring? a model with 1,000 billion weights, of which 4 of 64 experts are active: in memory 1,000 GB (FP8), fetched per token about {1000 * .1:.0f} GB")
