# Purpose: twelve versions have been tried out, the best one has 86.5%, five points more than the one that's running. Hurrah? If all twelve were equally good, one of them would be on top all the same. How much of the lead's left when it's asked again with new questions?
import random
def season(n_versions, spread, cases=200, base=.80, seed=0):
    r = random.Random(seed); T = [min(.99, max(.5, r.gauss(base, spread))) for _ in range(n_versions)]; score = lambda p: sum(r.random() < p for _ in range(cases)) / cases; S = [score(p) for p in T]; b = max(range(n_versions), key=lambda i: S[i]); return S[b] - base, score(T[b]) - base, T[b] - base, S, T, b
def shrink(S, cases=200):          # how much of the spread is chance? pull the results together by just that much
    m = sum(S) / len(S); v = sum((s - m) ** 2 for s in S) / (len(S) - 1); noise = m * (1 - m) / cases; k = max(0., 1 - noise / v) if v else 0.; return [m + k * (s - m) for s in S], k
if __name__ == "__main__":
    N = 4000; print("best of … versions, 200 cases, the running one has 80%\n\nversions | really different? | lead on the board | with new questions | after pulling together"); 
    for n, sp, name in ((1, 0, "no"), (5, 0, "no"), (12, 0, "no"), (40, 0, "no"), (12, .02, "a little (±2)"), (12, .05, "a lot (±5)")):
        R = [season(n, sp, seed=s) for s in range(N)]; k = [shrink(x[3])[0][x[5]] - .80 for x in R] if n > 1 else [0] * N; print(f"{n:8} | {name:17} | {sum(x[0] for x in R) / N * 100:+12.1f} pts | {sum(x[1] for x in R) / N * 100:+13.1f} pts | {sum(k) / N * 100:+.1f} pts")
    R = [season(12, .02, seed=s) for s in range(N)]; twice = 0
    for s in range(N):
        r = random.Random(s); _, _, _, S, T, _ = R[s]; top = sorted(range(12), key=lambda i: -S[i])[:3]; again = {i: sum(r.random() < T[i] for _ in range(600)) / 600 for i in top}; twice += T[max(again, key=again.get)] - .80
    print(f"\n12 versions, a little different: really gained by the one on top {sum(x[2] for x in R) / N * 100:+.1f} points, by the best of the top three after 600 new questions {twice / N * 100:+.1f}")
