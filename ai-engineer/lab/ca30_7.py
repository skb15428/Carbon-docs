# Purpose: “sold out”, after the click. The index is from last night, the price from this morning, and size 38 has been gone since ten. How do you keep what changes every minute out of an index that's rebuilt every night?
import numpy as np
def day(way, n=40_000, minutes=1440, searches=60_000, seed=0, sale=617):          # at 10:17 a sale begins: prices change, popular ones sell out
    r = np.random.default_rng(seed); pop = r.pareto(1.3, n) + .1; pop /= pop.sum(); stock = r.poisson(pop * 45 * 1440 * r.uniform(.5, 2.5, n)) + r.poisson(4, n) ; price = np.ones(n); IS, IP = stock > 0, price.copy(); out = np.zeros(5); buy = np.zeros(n); work = 0
    for m in range(minutes):
        if m == sale: k = r.choice(n, n // 4, replace=False); price[k] = .7; pop[k] *= 3; pop /= pop.sum(); work += len(k)
        b = r.poisson(pop * 45 * (3 if sale <= m < sale + 240 else 1)); b = np.minimum(b, stock); gone = (stock > 0) & (stock - b == 0); stock -= b; back = r.random(n) < .00004; stock[back] += 20; work += gone.sum() + back.sum(); late = {"index every night": 1e9, "index every hour": 60, "changes into the index, a minute": 1}.get(way, 1e9)
        if late < 1e9 and m % late == 0: IS, IP = stock > 0, price.copy()
        for _ in range(searches // minutes):
            C = np.minimum((np.searchsorted(cum(pop), r.random(60))), n - 1); C = np.unique(C)          # the found ones, more popular ones more often
            C = C[IS[C]] if "looked up" not in way else C; o = C[np.argsort(-pop[C])]
            if "looked up" in way: o = o[:50 if "50" in way else 10]; o = o[stock[o] > 0][:10]; shown = price[o]
            else: o = o[:10]; shown = IP[o]
            i = o[min(len(o) - 1, int(r.exponential(2)))] if len(o) else 0; out += (stock[i] <= 0, abs(price[i] - (shown[list(o).index(i)] if len(o) else 1)) > .01 if len(o) else 0, len(o) < 10, 1, 0)
    return out[:3] / out[3], work
_c = {}
def cum(p):
    k = id(p)
    if _c.get("k") != k or _c["s"] != p[0]: _c.update(k=k, s=p[0], c=np.cumsum(p))
    return _c["c"]
if __name__ == "__main__":
    print("a day with a sale from 10:17 on, 40,000 products, 60,000 searches\n\nway                              | clicked, sold out | clicked, other price | fewer than ten on the page")
    for w in ("index every night", "index every hour", "changes into the index, a minute", "10 found, looked up at the end", "50 found, looked up at the end"): (a, b, c), k = day(w); print(f"{w:33}| {a:17.1%} | {b:20.1%} | {c:.1%}")
    print(f"\nchanges that day: {k:,.0f}. A change in the text index costs about as much as writing the whole product anew (4 KB of text, 768 numbers); in the quick store 12 bytes")
    n = 50e6; print(f"50 million products × (stock, price, delivery day, 20 sizes as bits) 16 bytes = {n * 16 / 1e9:.1f} GB: fits into the memory of every search machine")
