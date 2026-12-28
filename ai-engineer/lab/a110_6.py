# Purpose: how many tokens to guess ahead? Too few: gains little. Too many: the later ones are hardly ever right and cost all the same. The best number by hit rate, and a rule that adjusts itself while writing: one more after a full hit, fewer after a miss.
import numpy as np
from a110_5 import pace
KS = range(0, 17); best = lambda n, a: max(KS, key=lambda k: pace(n, a, k))
def text(r, n=3000):          # a text with easy stretches (copied, code) and difficult ones: hit rate changes every 100 tokens
    return np.repeat(r.choice([.97, .8, .5, .25], n // 100, p=[.3, .25, .25, .2]), 100)
def write(A, rule, r, n=1):          # one person; rule(k, right) → next k. Returns tokens per second
    i, t, k = 0, 0., rule(None, None)
    while i < len(A):
        right = 0
        while right < k and i + right < len(A) and r.random() < A[i + right]: right += 1
        t += 1 / pace(n, 0., k); i += right + 1; k = rule(k, right)          # pace(…, 0) = one token per round: gives the length of a round
    return len(A) / t
fixed = lambda k: lambda *_: k
def adaptive(k, right): return 4 if k is None else min(16, k + 2) if right == k else max(1, (k + right) // 2)
if __name__ == "__main__":
    print("best number of guesses\nright | 1 person | 64 people | 200 people"); [print(f"{a:5.0%} | {best(1, a):8} | {best(64, a):9} | {best(200, a)}") for a in (.3, .5, .7, .8, .9, .97)]
    r = np.random.default_rng(0); T = [text(r) for _ in range(40)]; print("\na mixed text, one person: tokens per second"); [print(f"  {n:34} {np.mean([write(A, f, np.random.default_rng(1)) for A in T]):.0f}") for n, f in [("without guessing", fixed(0))] + [(f"always {k}", fixed(k)) for k in (2, 4, 8, 16)] + [("adjusts itself (1 to 16)", adaptive)]]
