# Purpose: two of ten places are sold. If they go to whoever pays most the search shows phone cases to somebody looking for a kettle. What does each rule bring today, and what's left after half a year?
import numpy as np
import ca30_2 as L
r = np.random.default_rng(6); Z = L.data(600, 12); n = len(L.S.P); pays = r.random(n) < .25; bid = np.where(pays, np.exp(r.normal(1.6, .6, n)), 0); SEE = 1 / np.arange(1, 11) ** .8; price = L.S.price; LIKE = np.array([.01, .04, .15, .3])
def page(d, way, f):
    q, st, I, X, fit, P = d; o = I[np.argsort(-f(X), kind="stable")]; guess = np.clip(f(X), -9, 9); g = dict(zip(I, 1 / (1 + np.exp(-guess * 1.2 - .5)))); A = [i for i in o if pays[i]]
    if way == "whoever bids most": A = sorted(np.where(pays)[0] if r.random() < .5 else A, key=lambda i: -bid[i])
    elif way != "no ads": A = sorted(A, key=lambda i: -bid[i] * g[i])
    if way == "bid × click, only if it fits": lim = sorted(g.values())[::-1][min(7, len(g) - 1)]; A = [i for i in A if g[i] >= lim]
    if way == "no ads": return o[:10], []
    ads = A[:2]; rest = [i for i in o if i not in ads]; slots = {0: 0, 4: 1}; out = []
    for k in range(10): out.append(ads[slots[k]] if k in slots and slots[k] < len(ads) else rest.pop(0))
    return np.array(out), ads
def day(way, f):
    ad = com = junk = sales = shown = 0.
    for d in Z:
        o, A = page(d, way, f); fit = d[4]; b = np.array([.0003, .004, .02, .07])[fit[o]] * np.exp(.55 * L.S.good[o] - .7 * L.rel[o]) * SEE; com += (b * price[o]).sum() * .12; sales += b.sum(); c = LIKE[fit[o]] * SEE; ad += sum(bid[i] * c[list(o).index(i)] for i in A); junk += sum(fit[i] < 2 for i in A); shown += len(A)
    k = 1000 / len(Z); return ad * k, com * k, sales * 100 / len(Z), junk / max(1, shown), shown / len(Z)
if __name__ == "__main__":
    A = L.data(1500, 11); f = L.fit("order", A, [d[4][d[2]] for d in A]); base = day("no ads", f); print("per 1,000 searches              | from ads ₹ | from sales ₹ (12%) | together | ads that don't fit | ads per page | after half a year")
    for w in ("no ads", "whoever bids most", "bid × click probability", "bid × click, only if it fits"): a, c, s, j, k = day(w, f); loyal = (1 - .25 * j * min(1, k / 2) - .6 * max(0, 1 - s / base[2]) * .5) if w != "no ads" else 1.; print(f"{w:32}| {a:10,.0f} | {c:18,.0f} | {a + c:8,.0f} | {j:18.0%} | {k:12.1f} | {(a + c) * loyal:,.0f}")
    print("“after half a year”: assumption: whoever keeps getting ads that don't fit, or finds less, searches less often here (up to a quarter less)")
