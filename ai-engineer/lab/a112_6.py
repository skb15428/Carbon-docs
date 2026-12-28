# Purpose: a million tokens. The notes don't fit on one card any more: spread them over several (ring attention). Each card holds a stretch of the text; the questions go round. Proof that the result is the same, and what a million tokens cost.
import numpy as np
r = np.random.default_rng(0); T, D = 4096, 64; K, V, Q = (r.normal(size=(T, D)) for _ in range(3))
def whole(q): w = q @ K.T / D ** .5; w = np.exp(w - w.max()); return w @ V / w.sum()
def ring(q, n):          # each card calculates its part: sum of the weights, weighted sum of the values, and the largest number (so that nothing overflows). These three are all that has to travel
    P = np.array_split(np.arange(T), n); part = []
    for p in P: z = q @ K[p].T / D ** .5; m = z.max(); w = np.exp(z - m); part.append((m, w.sum(), w @ V[p]))
    M = max(m for m, _, _ in part); s = sum(np.exp(m - M) * a for m, a, _ in part); return sum(np.exp(m - M) * v for m, _, v in part) / s
if __name__ == "__main__":
    print("largest deviation, attention over 4,096 tokens in pieces:", {n: f"{np.abs(whole(Q[5]) - ring(Q[5], n)).max():.0e}" for n in (2, 4, 8)}, "| travelling per question:", D + 2, "numbers instead of", 2 * T * D)
    print("\n70B model, notes in FP8 (0.164 MB per token)\ntokens    | notes  | × H100 just for them | reading on 8 × H100: weights + attention | writing: fetch per token")
    for n in (32_000, 128_000, 1_000_000): kv = n * .164 / 1000; w = n * 140e9; a = 2 * 2 * 80 * 8192 * n * n / 2; print(f"{n:9,} | {kv:3.0f} GB | {max(1, int(np.ceil(kv / 72))):20} | {w / (8 * .99e15):6.1f} s + {a / (8 * .99e15):6.1f} s{'':18} | {(70 + kv) / (8 * 2.01e3) * 1000:.0f} ms")
