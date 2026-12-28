# Purpose: do two people mark the same way? Cohen's kappa by hand: how much more do they agree than two dice that are weighted the same way? The 60 answers of version 2, marked twice by hand: generously ("the fact is right") and strictly ("I'd send it like that"), then with a written guide; and the tiny model that says yes to everything.
from hand import CAUSE, VOICE
N = 60; generous = [not (i in CAUSE and i not in (3, 23)) for i in range(N)]; strict = [i not in CAUSE and i not in VOICE for i in range(N)]
guide_a = [i not in CAUSE for i in range(N)]; guide_b = [i not in CAUSE and i not in (2, 46) for i in range(N)]; yes = [True] * N       # with the guide ("conditions must be named; the voice is marked separately") two borderline cases remain
def kappa(a, b): po = sum(x == y for x, y in zip(a, b)) / len(a); pa, pb = sum(a) / len(a), sum(b) / len(b); pe = pa * pb + (1 - pa) * (1 - pb); return po, pe, (po - pe) / (1 - pe) if pe < 1 else 0.
def table(a, b): return [[sum(x == i and y == j for x, y in zip(a, b)) for j in (True, False)] for i in (True, False)]
if __name__ == "__main__":
    print(f"{'who with whom':42} both good | only 1st | only 2nd | both bad | agree | by chance | kappa")
    for n, a, b in (("generous and strict, no guide", generous, strict), ("two people with a written guide", guide_a, guide_b), ("a person and “always yes”", guide_a, yes)): t = table(a, b); po, pe, k = kappa(a, b); print(f"{n:42} {t[0][0]:9} | {t[0][1]:8} | {t[1][0]:8} | {t[1][1]:8} | {po:5.0%} | {pe:9.0%} | {k:5.2f}")
    print(f"\nshare good according to: generous {sum(generous) / N:.0%}, strict {sum(strict) / N:.0%}. The same answers!"); d = [i for i in range(N) if generous[i] != strict[i]]; print(f"they differ on {len(d)}: {d}")
    print("\nrare mistakes, both people the same: 100 answers, 95% good, each overlooks half of the bad ones:"); a = [True] * 95 + [False] * 3 + [True] * 2; b = [True] * 95 + [True] * 2 + [False] * 1 + [True, False]; po, pe, k = kappa(a, b); print(f"  agree {po:.0%}, by chance {pe:.0%}, kappa {k:.2f}")
