# Purpose: “kurta”. For her or for him? At 400 or at 4,000? The shop knows what Asha has bought up to now. When does that help, and when does it get on her nerves because she's looking for a present?
import numpy as np
from bazaar import Shop, KIND
S = Shop(); r = np.random.default_rng(3); KINDS = [k for k in KIND if KIND[k][5]]; MED = {k: np.median([p["price"] for p in S.P if p["kind"] == k]) for k in KIND}; who = np.array([p["who"] for p in S.P]); brand = np.array([p["brand"] for p in S.P]); lp = np.array([np.log(p["price"] / MED[p["kind"]]) for p in S.P]); kind = np.array([p["kind"] for p in S.P])
class Person:
    def __init__(s): s.me, s.level, s.love = ("women", "men")[r.integers(2)], r.normal(0, .5), set(r.choice(sorted(set(brand)), 3, replace=False)); s.H = []
    def wants(s, gift): return s.me if not gift else r.choice([w for w in ("women", "men", "girls", "boys") if w != s.me])
    def buys(s, I, w): return .05 * np.where(who[I] == w, 1, .02) * np.exp(-(lp[I] - s.level) ** 2 / .35) * np.where(np.isin(brand[I], list(s.love)), 1.8, 1) * np.exp(.5 * S.good[I])
SEE = 1 / np.arange(1, 11) ** .8; BASE = np.array([p["rating"] for p in S.P]) + .25 * np.log1p([p["sold"] for p in S.P])
def rank(way, P, I, said):
    s = BASE[I].copy(); H = P.H
    if way == "for everybody the same" or not H: s += 3 * (who[I] == said) if said else 0; return I[np.argsort(-s)]
    n = len(H); w = {k: (sum(h[0] == k for h in H) + .5) / (n + 2) for k in ("women", "men", "girls", "boys")}; m, v = np.mean([h[1] for h in H]), 1 / (n + 1); b = {}; [b.__setitem__(h[2], b.get(h[2], 0) + 1) for h in H]
    if way == "always as before": s += 8 * np.array([w[x] > .5 for x in who[I]]) - 3 * np.abs(lp[I] - m) + 1. * np.array([b.get(x, 0) > 0 for x in brand[I]])
    else:
        g = (who[I] == said).astype(float) * 6 if said else 1.6 * np.log([w[x] for x in who[I]])          # what's been said counts more than any history
        s += g - 1.2 * (lp[I] - m * n / (n + 2)) ** 2 / (.35 + v) + .35 * np.log1p([b.get(x, 0) for x in brand[I]])
        if "mixed" in way and not said: o = I[np.argsort(-s)]; top = who[o[0]]; oth = [i for i in o if who[i] != top][:2]; rest = [i for i in o if i not in oth]; return np.array(rest[:5] + oth[:1] + rest[5:8] + oth[1:] + rest[8:])
    return I[np.argsort(-s)]
def shop(way, n=1200, past=8):
    out = {"own": [], "gift": []}
    for _ in range(n):
        P = Person()
        for _ in range(past): k = KINDS[r.integers(len(KINDS))]; I = np.where(kind == k)[0]; q = P.buys(I, P.wants(r.random() < .2)); i = r.choice(I, p=q / q.sum()); P.H.append((who[i], lp[i], brand[i]))
        for case in out: k = KINDS[r.integers(len(KINDS))]; I = np.where(kind == k)[0]; w = P.wants(case == "gift"); said = w if r.random() < (.35 if case == "own" else .6) else None; o = rank(way, P, I, said)[:10]; out[case].append((P.buys(o, w) * SEE).sum() * 100)
    a, b = np.mean(out["own"]), np.mean(out["gift"]); return a, b, .8 * a + .2 * b
CARE = "careful, what's said counts"
if __name__ == "__main__":
    print("purchases per 100 searches, 1,200 customers with 8 purchases each; every fifth search is for somebody else\n\norder                          | for himself | a present | all together")
    for w in ("for everybody the same", "always as before", "careful, what's said counts", "careful, first page mixed"): a, b, c = shop(w); print(f"{w:31}| {a:11.2f} | {b:9.2f} | {c:.2f}")
    print("\nfrom how many purchases on does it help? (careful, against the same for everybody)"); [print(f"   {n:2} purchases: {shop(CARE, 900, n)[2] / shop('for everybody the same', 900, n)[2] - 1:+.0%}") for n in (0, 1, 3, 10, 30)]
