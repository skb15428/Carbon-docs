# Purpose: five pages say 800 rupees rent, one says 400. Who's right? If the five have copied from each other, that's one voice. Four ways to decide, measured against the truth: 60 facts, all 420 pages of the invented web.
import numpy as np
from collections import Counter
from cityweb import KIND, pages, world
TRUST = {"office": 6., "newspaper": 2.5, "blog": 1.}
def votes(P, c): return [(p["says"][c], p) for p in P if c in p["says"]]
def first(L): return L[0][0]
def most(L): return Counter(v for v, _ in L).most_common(1)[0][0]
def independent(L): return most([(v, p) for v, p in {p["origin"]: (v, p) for v, p in L}.values()])
def weighed(L):          # one voice per origin, by kind, old ones count little
    C = Counter()
    for v, p in {p["origin"]: (v, p) for v, p in L}.values(): C[v] += TRUST[p["kind"]] * (.15 if p["year"] < 2024 else 1)
    return C.most_common(1)[0][0]
def sure(L): D = {p["origin"]: (v, p) for v, p in L}.values(); w = weighed(L); return sum(v == w for v, _ in D) >= 2 and sum(v == w for v, _ in D) >= 2 * sum(v != w and p["year"] > 2024 for v, p in D)
if __name__ == "__main__":
    P, W = pages(), world(); C = [c for c in W if votes(P, c)]; r = np.random.default_rng(0); part = lambda k: {c: [votes(P, c)[i] for i in r.permutation(len(votes(P, c)))[:k]] for c in C}
    print("way                                  | from 5 pages per fact | from all of them"); A, B = part(5), {c: votes(P, c) for c in C}
    for n, f in (("take the first", first), ("the majority of the pages", most), ("one voice per origin", independent), ("+ weigh by kind and age", weighed)): print(f"{n:36} | {np.mean([f(A[c]) == W[c] for c in C]):21.0%} | {np.mean([f(B[c]) == W[c] for c in C]):.0%}")
    S = [c for c in C if sure(A[c])]; print(f"\nfrom 5 pages “confirmed” (two independent ones, clear lead): {len(S)} of {len(C)} facts, {np.mean([weighed(A[c]) == W[c] for c in S]):.0%} of them right; the others: {np.mean([weighed(A[c]) == W[c] for c in C if c not in S]):.0%} → search on, or say so in the report")
