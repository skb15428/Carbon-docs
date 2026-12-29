# Purpose: twice the cards, twice as fast? A calculation: work per card, gradients over the line, waiting for the slowest. For 8 billion weights, with fast and slow connections, up to 512 cards.
import numpy as np
W, TOK = 8e9, 6e3          # weights; tokens per second one card manages (training, 8B)
def step(N, per_card, net, overlap=.7, jitter=.03, seed=0):          # seconds per step: calculate (the slowest of N counts) + passing round what doesn't fit beside the calculation
    c = per_card / TOK; slow = c * (1 + np.random.default_rng(seed).normal(0, jitter, (400, N)).max(1).mean() if N > 1 else 1); talk = 0 if N == 1 else 2 * (N - 1) / N * W * 2 / net; return slow + max(0, talk - overlap * c), talk
if __name__ == "__main__":
    print("each card always calculates 8,192 tokens per step\ncards | fast line, 400 GB/s: speed, efficiency | network, 50 GB/s | network, 5 GB/s")
    for N in (1, 2, 8, 64, 512): print(f"{N:5} | " + " | ".join((lambda s: f"{s:7.1f} × {s / N:5.0%}")(N * step(1, 8192, n)[0] / step(N, 8192, n)[0]) for n in (400e9, 50e9, 5e9)))
    print("\nthe same large group of 65,536 tokens shared out (50 GB/s)\ncards | tokens per card | speed | efficiency"); [print(f"{N:5} | {65536 // N:15,} | {step(1, 65536, 50e9)[0] / step(N, 65536 // N, 50e9)[0]:5.1f} | {step(1, 65536, 50e9)[0] / step(N, 65536 // N, 50e9)[0] / N:.0%}") for N in (1, 2, 8, 32, 64)]
    H = 359; T = 1e9; print(f"\n1 billion tokens of training at ₹{H} per card and hour:"); [print(f"   {N:3} cards: {T / (8192 * N) * step(N, 8192, 50e9)[0] / 3600:6.1f} hours, ₹{T / (8192 * N) * step(N, 8192, 50e9)[0] / 3600 * N * H:,.0f}") for N in (1, 8, 64)]
