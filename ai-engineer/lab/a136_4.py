# Purpose: 64 cards calculate in step, so the slowest one sets the pace for all. What does one lame card cost, how do you find it in the logs, and what about the worst kind: a card that quietly calculates wrongly?
import numpy as np
def steps(N, n=300, lame=None, by=1.0, seed=0): t = np.random.default_rng(seed).gamma(400, 1 / 400, (n, N)); t[:, lame] *= by if lame is not None else 1.; return t          # seconds each card needs for its share
def suspects(t, z=5):          # compare each card's median with the others' (robust: one outlier doesn't spoil the measure)
    m = np.median(t, 0); c = np.median(m); s = np.median(np.abs(m - c)) * 1.4826; return {int(i): f"{m[i] / c - 1:+.0%}" for i in np.nonzero((m - c) / s > z)[0]}
def check(grads, tol=1e-3):          # the same example calculated by neighbours too: who's outvoted?
    bad = []
    for i in range(len(grads)): a, b, c = grads[i], grads[(i + 1) % len(grads)], grads[(i + 2) % len(grads)]; bad += [i] if np.abs(a - b).max() > tol and np.abs(a - c).max() > tol and np.abs(b - c).max() <= tol else []
    return bad
if __name__ == "__main__":
    print("64 cards, 1 second of work each                 | time per step | cost of the month at ₹359 per card and hour")
    for n, t in (("all the same", steps(64)), ("one card 10% slower", steps(64, lame=17, by=1.1)), ("one card at half speed (too hot)", steps(64, lame=17, by=2.))): s = t.max(1).mean(); print(f"{n:47} | {s:11.2f} s | ₹{s / steps(64).max(1).mean() * 720 * 64 * 359:,.0f}")
    print("\nin the log it says only “step 2.0 s” for all 64. Time WITHOUT waiting, per card →", suspects(steps(64, lame=17, by=2.)), "| 10% slower →", suspects(steps(64, lame=17, by=1.1)), "| healthy →", suspects(steps(64)))
    r = np.random.default_rng(1); g = r.normal(size=1000); G = [g + r.normal(0, 1e-6, 1000) for _ in range(8)]; G[5] = G[5].copy(); G[5][123] += 40; mean = np.mean(G, 0); print(f"\none card has a single wrong number: the average of all is off by {np.abs(mean - g).max():.1f} in one place, no error message; the vote among neighbours finds card {check(G)}")
