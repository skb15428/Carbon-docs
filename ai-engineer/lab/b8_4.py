# Purpose: speculative decoding in miniature: a tiny model guesses k pieces, the real model checks them all in one pass and keeps the ones it agrees with. Same text as the real model alone; how much faster depends on how often the guesses are right.
import time, numpy as np, torch
from b8_1 import load, tok, scores
torch.set_num_threads(2)

@torch.no_grad()
def plain(m, ids, n):
    out = list(ids)
    for _ in range(n): out.append(int(scores(m, out).argmax()))
    return out[len(ids):], n                                      # pieces, passes of the big model
@torch.no_grad()
def speculative(big, small, ids, n, k):
    out, passes, kept = list(ids), 0, []
    while len(out) - len(ids) < n:
        guess = []
        for _ in range(k): guess.append(int(scores(small, out + guess).argmax()))      # cheap: the small model writes k pieces
        z = big(torch.tensor([(out + guess)[-big.c.T:]]))[0, -k - 1:].argmax(-1).tolist(); passes += 1   # one pass: the big model's own choice after every prefix
        a = 0
        while a < k and guess[a] == z[a]: a += 1                  # keep guesses up to the first disagreement
        out += guess[:a] + [z[a]]; kept.append(a)                 # plus one piece from the big model itself, always
    return out[len(ids):][:n], passes, np.mean(kept)

if __name__ == "__main__":
    big, small = load("main_4000"), load("w64_1000"); n = 120
    P = [tok.encode(t) for t in ("Return the number of", "If True, the", "Create a new", "This function")]
    print(f"small model: {sum(p.numel() for p in small.parameters()) / 1e6:.2f} million numbers, big: {sum(p.numel() for p in big.parameters()) / 1e6:.2f}")
    t = time.perf_counter(); ref = [plain(big, p, n)[0] for p in P]; base = time.perf_counter() - t
    print(f"big model alone: {len(P) * n / base:5.1f} pieces a second, 1 pass of the big model per piece")
    print(" k | guesses kept per round | big passes per piece | pieces a second | speed-up | same text")
    for k in (1, 2, 4, 6, 8):
        t = time.perf_counter(); R = [speculative(big, small, p, n, k) for p in P]; s = time.perf_counter() - t
        same = all(r[0] == f for r, f in zip(R, ref))
        print(f"{k:2} | {np.mean([r[2] for r in R]):10.2f} of {k}         | {sum(r[1] for r in R) / (len(P) * n):12.2f}         | {len(P) * n / s:9.1f}       | {base / s:5.2f}×   | {same}")

    # sampling instead of greedy: accept a guess x with chance min(1, p(x)/q(x)), else draw from what's left of p. Checked here on one real position:
    ids = tok.encode("Return the number of"); p = scores(big, ids).softmax(-1).double().numpy(); q = scores(small, ids).softmax(-1).double().numpy(); p, q = p / p.sum(), q / q.sum()
    rng = np.random.default_rng(0); N = 200_000; x = rng.choice(len(q), N, p=q); ok = rng.random(N) < np.minimum(1, p[x] / q[x])
    rest = np.maximum(p - q, 0); rest /= rest.sum(); y = np.where(ok, x, rng.choice(len(p), N, p=rest))
    got = np.bincount(y, minlength=len(p)) / N
    print(f"\nsampling version, {N:,} draws at one position: {ok.mean():.0%} of guesses accepted; "
          f"distance to the big model's chances {0.5 * np.abs(got - p).sum():.3f} (the small model's own: {0.5 * np.abs(q - p).sum():.3f}; "
          f"drawing straight from the big model: {0.5 * np.abs(np.bincount(rng.choice(len(p), N, p=p), minlength=len(p)) / N - p).sum():.3f}, just the noise of {N:,} draws)")
    t = time.perf_counter(); [scores(small, ids + [0] * 100) for _ in range(50)]; ts = time.perf_counter() - t
    t = time.perf_counter(); [scores(big, ids + [0] * 100) for _ in range(50)]; tb = time.perf_counter() - t
    print(f"one pass over 104 pieces: small {ts / 50 * 1000:.1f} ms, big {tb / 50 * 1000:.1f} ms: the small one is only {tb / ts:.1f}× cheaper here")
