# Purpose: missed or wrongly removed: both hurt, but not equally. And if only 3 of 1,000 posts are bad, even a good filter hits mostly innocent people. Different limits per kind of harm, and more answers than “away” and “stays”.
import numpy as np
R = np.random.default_rng(0); N = 2_000_000; KIND = {"advertising": (.006, 1, 4), "fraud": (.002, 60, 6), "insult": (.004, 5, 8)}          # share, harm if missed, harm if wrongly removed (points)
def scores(share): bad = R.random(N) < share; return bad, np.where(bad, R.normal(2.2, 1.1, N), R.normal(-2.2, 1.1, N))
if __name__ == "__main__":
    print("kind        | limit | found | of the removed ones right | harm per million: missed + wrongly removed")
    for k, (p, m, f) in KIND.items():
        bad, s = scores(p); L = np.linspace(-1, 5, 61); C = [((bad & (s < l)).sum() * m, (~bad & (s >= l)).sum() * f) for l in L]; best = L[int(np.argmin([sum(c) for c in C]))]
        for l, n in ((0., "one for all"), (best, "its own")): r = s >= l; print(f"{k:11} | {l:5.1f} | {(bad & r).sum() / bad.sum():5.0%} | {(bad & r).sum() / r.sum():25.0%} | {(bad & ~r).sum() * m * 1e6 / N:7,.0f} + {(~bad & r).sum() * f * 1e6 / N:,.0f}  ({n})")
    bad, s = scores(.004); harm = lambda lo, hi: ((bad & (s < lo)).sum() * 5 + (~bad & (s >= hi)).sum() * 8 + (bad & (s >= lo) & (s < hi)).sum() * 5 * .25 + (~bad & (s >= lo) & (s < hi)).sum() * 8 * .1) * 1e6 / N
    G = np.linspace(-1, 5, 25); one = min((harm(a, a), a) for a in G); two = min((harm(a, b), a, b) for a in G for b in G if b > a); print(f"\ninsults, with a middle answer: unsure ones are shown to fewer people (a quarter of the harm if bad, a tenth if fine)\n   removed or stays, limit {one[1]:.1f}:                     harm {one[0]:,.0f} per million\n   fewer see it from {two[1]:.1f}, removed from {two[2]:.1f}:       harm {two[0]:,.0f} per million")
